import logging

from src.kitchan.modules.integraciones.uber.domain.ports import (
    UberTokenCachePort,
    UberApiPort,
)
from src.kitchan.modules.integraciones.uber.domain.models import (
    KitchanOrderDTO,
    KitchanOrderItem,
)
from src.kitchan.modules.integraciones.core.domain.inter_module_ports import (
    OrderDispatcherPort,
)

logger = logging.getLogger(__name__)

# Estados en los que Uber ya no considera abierto el pedido.
ESTADOS_CERRADOS_UBER = {"DENIED", "CANCELED", "FAILED"}
from src.kitchan.modules.integraciones.uber.domain.ports import (
    UberTokenCachePort,
    UberApiPort,
)
from src.kitchan.modules.integraciones.uber.domain.models import (
    KitchanOrderDTO,
    KitchanOrderItem,
)


class UberOrderUseCase:
    def __init__(
        self,
        token_cache: UberTokenCachePort,
        uber_api: UberApiPort,
        order_dispatcher: OrderDispatcherPort,
    ):
        self.token_cache = token_cache
        self.uber_api = uber_api
        self.order_dispatcher = order_dispatcher

    def map_uber_to_kitchan(
        self, uber_json: dict, restaurante_id: str
    ) -> KitchanOrderDTO:
        """Capa Anticorrupción: Traduce el JSON caótico de Uber a nuestro modelo limpio."""

        # Extraemos al cliente (Uber lo anida bajo 'eater')
        cliente = uber_json.get("eater", {}).get("first_name", "Cliente Desconocido")

        # Extraemos el total (Uber lo anida bajo 'payment' -> 'charges' -> 'total' y viene como objeto)
        # Nota: Ajustar esto según el payload exacto de tu país, usualmente viene en formato string o entero centavos.
        total_price = float(
            uber_json.get("payment", {})
            .get("charges", {})
            .get("total", {})
            .get("amount", 0.0)
        )

        items_kitchan = []
        for item in uber_json.get("cart", {}).get("items", []):
            items_kitchan.append(
                KitchanOrderItem(
                    nombre=item.get("title", "Item Desconocido"),
                    cantidad=item.get("quantity", 1),
                    precio_unitario=float(
                        item.get("price", {}).get("unit_price", {}).get("amount", 0.0)
                    ),
                    notas_especiales=item.get("special_instructions", ""),
                )
            )

        return KitchanOrderDTO(
            id_externo=uber_json.get("id"),
            restaurante_id=restaurante_id,
            nombre_cliente=cliente,
            items=items_kitchan,
            total=total_price,
            estado="PENDING",
        )

    async def accept_order_in_uber(self, order_id: str, restaurante_id: str) -> bool:
        """Flujo cuando el usuario presiona 'Aceptar' en el frontend de Kitchan."""
        # 1. Recuperamos el token de Redis
        token = await self.token_cache.get_app_token(restaurante_id)
        if not token:
            raise ValueError(
                "Token de Uber no encontrado o expirado. Vuelva a conectar la tienda."
            )

        # 2. Llamamos a Uber para aceptar la orden
        await self.uber_api.accept_order(order_id, token)

        print(f"✅ [NEGOCIO] Orden {order_id} aceptada exitosamente en Uber.")

        # 3. Sincronizamos el estado en KITCHAN (dispara el evento WS del KDS)
        await self.order_dispatcher.dispatch_order_status_update(
            origen="UBER_EATS", id_externo=order_id, nuevo_estado="EN_PREPARACION"
        )
        return True

    async def _asegurar_cerrado_en_uber(
        self, order_id: str, token: str, explanation: str
    ) -> None:
        """deny_pos_order responde 204 aunque el pedido siga en CREATED (visto en
        el sandbox: el cliente seguía viendo "Pedido recibido"). Si Uber no lo
        cerró, se cancela con el endpoint de cancel, que sí lo cierra."""
        try:
            detalle = await self.uber_api.get_order_details(order_id, token)
        except Exception:
            logger.warning(
                "No se pudo confirmar en Uber el estado del pedido %s", order_id
            )
            return
        if detalle.get("current_state") in ESTADOS_CERRADOS_UBER:
            return
        logger.warning(
            "Uber dejó el pedido %s en %s tras rechazarlo; se cancela",
            order_id,
            detalle.get("current_state"),
        )
        await self.uber_api.cancel_order(
            order_id, token, "OTHER", explanation or "Cancelado desde KITCHAN"
        )

    async def deny_order_in_uber(
        self, order_id: str, restaurante_id: str, reason: str, explanation: str
    ) -> bool:
        # 1. Recuperamos el token (mismo bug que accept: get_token() leía una
        # clave que nunca se escribe; el correcto es el app token).
        token = await self.token_cache.get_app_token(restaurante_id)
        if not token:
            raise ValueError("Token de Uber expirado o no encontrado.")

        # 2. Ejecutamos el rechazo
        await self.uber_api.deny_order(order_id, token, reason, explanation)
        await self._asegurar_cerrado_en_uber(order_id, token, explanation)

        print(f"❌ [NEGOCIO] Orden {order_id} rechazada en Uber. Razón: {explanation}")

        # 3. Sincronizamos el estado en KITCHAN (dispara el evento WS del KDS)
        await self.order_dispatcher.dispatch_order_status_update(
            origen="UBER_EATS", id_externo=order_id, nuevo_estado="CANCELADA"
        )
        return True

    async def cancel_order_in_uber(
        self,
        order_id: str,
        restaurante_id: str,
        reason: str,
        details: str | None = None,
    ) -> bool:
        """Cancela un pedido YA ACEPTADO. deny_order_in_uber solo sirve
        antes de la aceptación; para cancelar después hay que usar el
        endpoint de cancel de Uber, no deny."""
        token = await self.token_cache.get_app_token(restaurante_id)
        if not token:
            raise ValueError("Token de Uber expirado o no encontrado.")

        await self.uber_api.cancel_order(order_id, token, reason, details)

        print(f"❌ [NEGOCIO] Orden {order_id} cancelada en Uber. Razón: {reason}")

        # Sincronizamos el estado en KITCHAN (dispara el evento WS del KDS).
        # Si el pedido ya está en LISTA, ActualizarEstadoPedidoUseCase
        # ignora este intento de cancelación (la cocina ya cumplió).
        await self.order_dispatcher.dispatch_order_status_update(
            origen="UBER_EATS", id_externo=order_id, nuevo_estado="CANCELADA"
        )
        return True

    async def mark_order_ready_in_uber(
        self, order_id: str, restaurante_id: str
    ) -> bool:

        token = await self.token_cache.get_app_token(restaurante_id)
        print("🔥 TOKEN UBER:", token)

        if not token:
            raise ValueError("App Token de Uber no encontrado o expirado.")

        await self.uber_api.mark_order_ready(order_id=order_id, access_token=token)

        print(f"✅ [NEGOCIO] Orden {order_id} " "marcada como READY en Uber.")

        # Sincronizamos el estado en KITCHAN (dispara el evento WS del KDS)
        await self.order_dispatcher.dispatch_order_status_update(
            origen="UBER_EATS", id_externo=order_id, nuevo_estado="LISTA"
        )

        return True

    async def get_delivery_order_status(
        self, order_id: str, restaurante_id: str
    ) -> dict:

        token = await self.token_cache.get_app_token(restaurante_id)

        if not token:
            raise ValueError("App Token de Uber no encontrado o expirado.")

        return await self.uber_api.get_delivery_order_details(
            order_id=order_id, access_token=token
        )
