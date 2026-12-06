"""Datos de demostración: usuarios, catálogo y ~30 días de ventas realistas (semilla fija)."""
from __future__ import annotations

import random
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Product, Sale, SaleItem, User
from .security import hash_password

# (sku, nombre, categoría, precio MXN, costo MXN)
CATALOG = [
    ("ABR-001", "Arroz 1 kg", "Abarrotes", 28.5, 21),
    ("ABR-002", "Frijol negro 900 g", "Abarrotes", 36, 27),
    ("ABR-003", "Aceite vegetal 1 L", "Abarrotes", 44, 34),
    ("ABR-004", "Azúcar estándar 1 kg", "Abarrotes", 31, 24),
    ("ABR-005", "Pasta spaghetti 200 g", "Abarrotes", 12.5, 8.5),
    ("ABR-006", "Atún en agua 140 g", "Abarrotes", 23, 16.5),
    ("LAC-001", "Leche entera 1 L", "Lácteos", 27, 21),
    ("LAC-002", "Yogurt natural 1 kg", "Lácteos", 45, 33),
    ("LAC-003", "Queso panela 400 g", "Lácteos", 68, 49),
    ("LAC-004", "Crema 450 ml", "Lácteos", 39, 29),
    ("LAC-005", "Mantequilla 90 g", "Lácteos", 29, 21),
    ("BEB-001", "Agua purificada 1.5 L", "Bebidas", 14, 8),
    ("BEB-002", "Refresco cola 2 L", "Bebidas", 33, 24),
    ("BEB-003", "Jugo de naranja 1 L", "Bebidas", 38, 27),
    ("BEB-004", "Café soluble 120 g", "Bebidas", 89, 64),
    ("BEB-005", "Cerveza lager 355 ml", "Bebidas", 24, 17),
    ("LIM-001", "Detergente 1 kg", "Limpieza", 52, 38),
    ("LIM-002", "Cloro 950 ml", "Limpieza", 19, 12),
    ("LIM-003", "Papel higiénico 12 rollos", "Limpieza", 96, 70),
    ("LIM-004", "Jabón de trastes 750 ml", "Limpieza", 34, 24),
    ("PAN-001", "Pan blanco grande", "Panadería", 42, 31),
    ("PAN-002", "Tortillas de maíz 1 kg", "Panadería", 24, 18),
    ("PAN-003", "Bolillo (pieza)", "Panadería", 3.5, 2),
    ("PAN-004", "Galletas surtidas 500 g", "Panadería", 41, 29),
    ("FRU-001", "Plátano 1 kg", "Frutas y verduras", 22, 14),
    ("FRU-002", "Jitomate 1 kg", "Frutas y verduras", 26, 17),
    ("FRU-003", "Aguacate 1 kg", "Frutas y verduras", 58, 42),
    ("FRU-004", "Limón 1 kg", "Frutas y verduras", 30, 20),
]

# Productos que quedarán con inventario bajo para que el dashboard muestre alertas.
LOW_STOCK_SKUS = {"LAC-003", "BEB-004", "LIM-003", "FRU-003"}


def seed_users(db: Session) -> None:
    if db.scalar(select(func.count(User.id))):
        return
    db.add_all(
        [
            User(username="admin", password_hash=hash_password("admin123"), role="admin"),
            User(username="caja", password_hash=hash_password("caja123"), role="cashier"),
        ]
    )
    db.commit()


def seed_demo(db: Session) -> None:
    seed_users(db)
    if db.scalar(select(func.count(Product.id))):
        return

    rng = random.Random(42)
    products = [
        Product(sku=s, name=n, category=c, price_cents=round(p * 100), cost_cents=round(k * 100),
                stock=0, min_stock=12)
        for s, n, c, p, k in CATALOG
    ]
    db.add_all(products)
    db.flush()
    cashiers = list(db.scalars(select(User)))

    sold = {p.id: 0 for p in products}
    today = date.today()
    now = datetime.now()
    for offset in range(29, -1, -1):
        day = today - timedelta(days=offset)
        busy = 1.4 if day.weekday() >= 4 else 1.0  # más tráfico jueves a domingo
        for _ in range(int(rng.randint(18, 34) * busy)):
            when = datetime.combine(day, datetime.min.time()) + timedelta(
                hours=rng.randint(8, 21), minutes=rng.randint(0, 59)
            )
            if when > now:
                continue
            sale = Sale(created_at=when, cashier_id=rng.choice(cashiers).id,
                        payment_method=rng.choice(["efectivo", "efectivo", "tarjeta"]))
            total = 0
            for product in rng.sample(products, rng.randint(1, 6)):
                qty = rng.randint(1, 4)
                sold[product.id] += qty
                total += qty * product.price_cents
                sale.items.append(SaleItem(product_id=product.id, quantity=qty,
                                           unit_price_cents=product.price_cents,
                                           unit_cost_cents=product.cost_cents))
            sale.total_cents = total
            db.add(sale)

    for product in products:
        buffer = rng.randint(0, 6) if product.sku in LOW_STOCK_SKUS else rng.randint(25, 90)
        product.stock = buffer
    db.commit()
