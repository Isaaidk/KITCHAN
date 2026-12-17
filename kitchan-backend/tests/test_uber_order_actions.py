"""Rechazar un pedido de Uber: el sandbox responde 204 a deny_pos_order pero deja
el pedido en CREATED (el cliente sigue viendo "Pedido recibido"). El caso de uso
debe confirmar el estado y cancelar con el endpoint de cancel si no se cerró.
"""

import pytest

from src.kitchan.modules.integraciones.uber.application.order_use_cases import (
    UberOrderUseCase,
)
from src.kitchan.modules.integraciones.uber.domain.ports import (
    UberApiPort,
    UberTokenCachePort,
)

RESTAURANTE = "rest-1"


class TokenCacheFalso(UberTokenCachePort):
    def __init__(self, token="token-de-app"):
        self.token = token

    async def get_app_token(self, restaurante_id):
        return self.token

    async def save_app_token(self, restaurante_id, token, expires_in):
        pass

    async def save_provisioning_token(self, *args, **kwargs):
        pass

    async def get_provisioning_token(self, restaurante_id):
        return None

    async def save_store_mapping(self, store_id, restaurante_id):
        pass

    async def get_restaurante_id_by_store(self, store_id):
        return None


class UberApiFalsa(UberApiPort):
    """Nunca sale a la red. `estado_tras_deny` es lo que Uber informa luego."""

    def __init__(self, estado_tras_deny="DENIED", falla_detalle=False):
        self.estado = estado_tras_deny
        self.falla_detalle = falla_detalle
        self.llamadas: list[tuple] = []

    async def get_order_details(self, order_id, access_token):
        if self.falla_detalle:
            raise RuntimeError("Uber no responde")
        return {"id": order_id, "current_state": self.estado}

    async def accept_order(self, order_id, access_token, reason="Accepted"):
        return True

    async def deny_order(self, order_id, access_token, reason, explanation):
        self.llamadas.append(("deny", order_id))
        return True

    async def cancel_order(self, order_id, access_token, reason, details=None):
        self.llamadas.append(("cancel", order_id, reason, details))
        self.estado = "CANCELED"
        return True

    async def mark_order_ready(self, order_id, access_token):
        return True

    async def get_delivery_order_details(self, order_id, access_token):
        return {}


class DispatcherFalso:
    def __init__(self):
        self.actualizaciones: list[tuple] = []

    async def dispatch_order_status_update(self, origen, id_externo, nuevo_estado):
        self.actualizaciones.append((origen, id_externo, nuevo_estado))


def _caso(api):
    despachador = DispatcherFalso()
    return UberOrderUseCase(TokenCacheFalso(), api, despachador), despachador


@pytest.mark.asyncio
async def test_rechazo_que_uber_cierra_no_vuelve_a_cancelar():
    api = UberApiFalsa(estado_tras_deny="DENIED")
    caso, despachador = _caso(api)

    await caso.deny_order_in_uber("U-1", RESTAURANTE, "OTHER", "Sin stock")

    assert [llamada[0] for llamada in api.llamadas] == ["deny"]
    assert despachador.actualizaciones == [("UBER_EATS", "U-1", "CANCELADA")]


@pytest.mark.asyncio
async def test_si_uber_deja_el_pedido_en_created_se_cancela_con_cancel():
    api = UberApiFalsa(estado_tras_deny="CREATED")
    caso, despachador = _caso(api)

    await caso.deny_order_in_uber("U-2", RESTAURANTE, "OTHER", "Sin stock")

    assert api.llamadas == [
        ("deny", "U-2"),
        ("cancel", "U-2", "OTHER", "Sin stock"),
    ]
    assert despachador.actualizaciones == [("UBER_EATS", "U-2", "CANCELADA")]


@pytest.mark.asyncio
async def test_sin_explicacion_el_cancel_lleva_un_detalle_por_defecto():
    api = UberApiFalsa(estado_tras_deny="CREATED")
    caso, _ = _caso(api)

    await caso.deny_order_in_uber("U-3", RESTAURANTE, "OTHER", "")

    assert api.llamadas[-1][3] == "Cancelado desde KITCHAN"


@pytest.mark.asyncio
async def test_si_no_se_puede_consultar_a_uber_el_rechazo_sigue_su_curso():
    api = UberApiFalsa(falla_detalle=True)
    caso, despachador = _caso(api)

    await caso.deny_order_in_uber("U-4", RESTAURANTE, "OTHER", "Sin stock")

    assert [llamada[0] for llamada in api.llamadas] == ["deny"]
    assert despachador.actualizaciones == [("UBER_EATS", "U-4", "CANCELADA")]
