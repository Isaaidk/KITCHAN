"""Dominio compartido de integraciones: puerto de salida que cualquier
integración (Uber, Rappi, ...) usa para enviar pedidos al módulo de
Pedidos, sin conocer su base de datos ni su modelo de persistencia.
"""

from abc import ABC, abstractmethod
from src.kitchan.modules.integraciones.core.domain.entities import KitchanOrderDTO


class OrderDispatcherPort(ABC):
    """
    Puerto de salida. Integraciones usará esto para enviar pedidos limpios
    a cualquier otro módulo del sistema, sin acoplarse a su base de datos.
    """

    @abstractmethod
    async def dispatch_new_order(self, order: KitchanOrderDTO) -> str:
        """Debe enviar la orden y retornar el ID interno generado en Kitchan"""
        pass

    @abstractmethod
    async def dispatch_order_items_update(self, order: KitchanOrderDTO) -> bool:
        """
        Reemplaza productos y total de un pedido que sigue pendiente (NUEVA) y
        pertenece a order.restaurante_id. Retorna False si no se pudo.
        """
        pass

    @abstractmethod
    async def order_already_exists(self, origen: str, id_externo: str) -> bool:
        """
        Permite a una integración comprobar, antes de despachar, si un pedido
        con ese id externo ya fue creado — necesario para integraciones cuyo
        proveedor puede reenviar la misma notificación más de una vez (ej.
        Rappi documenta explícitamente entregas duplicadas), sin que la
        integración tenga que acoplarse al repositorio de Pedidos.
        """
        pass

    @abstractmethod
    async def order_belongs_to_restaurant(
        self, origen: str, id_externo: str, restaurante_id: str
    ) -> bool:
        """
        Indica si el pedido (identificado por el id de la plataforma externa)
        existe y pertenece a ese restaurante. Las acciones del KDS lo usan
        para que un usuario no pueda operar pedidos de otro restaurante: las
        credenciales de Rappi son de aplicación, no por tenant.
        """
        pass

    @abstractmethod
    async def dispatch_order_status_update(
        self, origen: str, id_externo: str, nuevo_estado: str
    ) -> bool:
        """
        Actualiza el estado (cocina) de un pedido ya existente, identificado
        por el id que le dio la plataforma externa. Retorna True si se
        encontró y actualizó el pedido.
        """
        pass

    @abstractmethod
    async def dispatch_delivery_status_update(
        self, origen: str, id_externo: str, estado_entrega: str
    ) -> bool:
        """
        Actualiza el estado de entrega/delivery (courier) de un pedido ya
        existente. Retorna True si se encontró y actualizó el pedido.
        """
        pass
