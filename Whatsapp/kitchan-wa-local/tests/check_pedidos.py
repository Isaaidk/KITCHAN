"""Autocomprobación del inventario y de "agregar productos".
Uso (desde Whatsapp/kitchan-wa-local): python tests/check_pedidos.py
"""
import asyncio
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ["GEMINI_API_KEY"] = ""  # sin IA ni red

from fastapi.testclient import TestClient  # noqa: E402

from app import inventory, kitchan, main  # noqa: E402

sent: list[str] = []
kitchan_result = ["ok"]
PHONE = "593900000000"


async def fake_text(to, body):
    sent.append(body)


async def fake_buttons(to, body, buttons):
    sent.append(body)


async def fake_send_order(order):
    return True, ""


async def fake_update(order):
    return kitchan_result[0]


async def nothing(*args, **kwargs):
    return None


main.send_whatsapp_text = fake_text
main.send_buttons = fake_buttons
main.send_menu_list = nothing
main.notify_order = nothing
kitchan.send_order = fake_send_order
kitchan.update_order = fake_update


async def stock(product_id):
    return next(p["stock"] for p in await inventory.get_products() if p["id"] == product_id)


async def say(text, reply_id=""):
    await main.handle_customer_text(PHONE, text, reply_id)


def order_row():
    with main.db() as conn:
        return dict(conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 1").fetchone())


async def go():
    product = {"id": "T-1", "title": "Latte", "description": "", "price": 3.0, "currency": "USD",
               "image_link": "", "stock": 5, "available": True}
    await inventory.save_product(product)
    assert await inventory.change_stock([{"product_id": "T-1", "quantity": 9}], -1), "no debe sobrevender"
    assert await stock("T-1") == 5

    main.create_ai_order(PHONE, "Ana", "Test", "Efectivo", [((await inventory.get_products())[-1], 1, "")])

    async def add_two():
        await say("agregar")
        await say("Latte", "T-1")
        await say("Latte", "T-1")
        await say("Confirmar", "ad:confirm")

    await add_two()
    assert order_row()["total"] == 9.0, order_row()
    assert await stock("T-1") == 3

    kitchan_result[0] = "locked"  # el restaurante aceptó mientras el cliente elegía
    await add_two()
    assert order_row()["total"] == 9.0 and await stock("T-1") == 3
    assert "ya tomó tu pedido" in sent[-1]

    with main.db() as conn:
        conn.execute("UPDATE orders SET status='preparando'")
        conn.commit()
    await say("agregar")
    assert "No tienes un pedido pendiente" in sent[-1]

    main.save_checkout(PHONE, step="first_name", cart_json="[]")
    await say("Ana")
    assert "nombre y apellido" in sent[-1]
    await say("ana maría pérez lópez")
    co = main.get_checkout(PHONE)
    assert (co["step"], co["first_name"], co["last_name"]) == ("delivery", "Ana María", "Pérez López"), co
    main.clear_checkout(PHONE)

    local = TestClient(main.app, base_url="http://127.0.0.1")
    assert local.get("/api/orders").status_code == 200
    assert local.get("/api/orders", headers={"cf-connecting-ip": "1.2.3.4"}).status_code == 403
    public = TestClient(main.app, base_url="https://algo.trycloudflare.com")
    assert public.get("/api/messages").status_code == 403
    assert public.get("/health").status_code == 200
    print("OK")


asyncio.run(go())
