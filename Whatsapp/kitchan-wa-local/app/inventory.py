"""Menú y stock de la cafetería, en la base de datos local del bot (SQLite).

La primera vez la tabla se llena con `menu_inicial.csv`; después se administra
desde el panel. `stock` vacío significa que ese producto no lleva control de unidades.
"""
import csv
import os
import sqlite3
from contextlib import closing
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.getenv("DATABASE_PATH", "./data/whatsapp.db"))
if not DB_PATH.is_absolute():
    DB_PATH = BASE_DIR / DB_PATH
SEED = BASE_DIR / "menu_inicial.csv"
FIELDS = ("id", "title", "description", "price", "currency", "image_link", "stock", "available")


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def init() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(_db()) as conn, conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS products (
            id TEXT PRIMARY KEY COLLATE NOCASE,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            price REAL NOT NULL CHECK(price >= 0),
            currency TEXT NOT NULL DEFAULT 'USD',
            image_link TEXT NOT NULL DEFAULT '',
            stock INTEGER CHECK(stock >= 0),
            available INTEGER NOT NULL DEFAULT 1
        )""")
        if conn.execute("SELECT 1 FROM products LIMIT 1").fetchone() or not SEED.exists():
            return
        with SEED.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                row["stock"] = None if row["stock"] == "" else int(row["stock"])
                conn.execute(f"INSERT INTO products({','.join(FIELDS)}) VALUES({','.join('?' * len(FIELDS))})",
                             [row[k] for k in FIELDS])


def _product(row: sqlite3.Row) -> dict:
    product = dict(row)
    product["available"] = bool(row["available"]) and (row["stock"] is None or row["stock"] > 0)
    product["enabled"] = bool(row["available"])
    return product


async def get_products() -> list[dict]:
    with closing(_db()) as conn:
        return [_product(r) for r in conn.execute("SELECT * FROM products ORDER BY rowid")]


async def save_product(product: dict) -> None:
    """Crea el producto o reemplaza sus datos."""
    columns = ",".join(FIELDS)
    updates = ",".join(f"{k}=excluded.{k}" for k in FIELDS[1:])
    with closing(_db()) as conn, conn:
        conn.execute(f"INSERT INTO products({columns}) VALUES({','.join('?' * len(FIELDS))}) "
                     f"ON CONFLICT(id) DO UPDATE SET {updates}", [product[k] for k in FIELDS])


async def change_stock(items: list[dict], sign: int) -> list[str]:
    """Descuenta (sign=-1) o repone (sign=+1) stock. Devuelve los problemas; al
    descontar no cambia nada si hay alguno."""
    wanted: dict[str, int] = {}
    for it in items:
        key = str(it["product_id"]).lower()
        wanted[key] = wanted.get(key, 0) + int(it["quantity"])
    with closing(_db()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")  # dos confirmaciones a la vez no venden la misma unidad
        problems, plan = [], []
        for product_id, quantity in wanted.items():
            row = conn.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
            if not row:
                problems.append(f"Producto {product_id} no existe")
            elif sign < 0 and not _product(row)["available"]:
                problems.append(f"{row['title']} está agotado")
            elif row["stock"] is not None:
                if sign < 0 and row["stock"] < quantity:
                    problems.append(f"De {row['title']} solo quedan {row['stock']}")
                else:
                    plan.append((row["stock"] + sign * quantity, product_id))
        if problems and sign < 0:
            return problems
        conn.executemany("UPDATE products SET stock=? WHERE id=?", plan)
    return problems
