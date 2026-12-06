"""Pruebas de integración de la API: auth, permisos, reglas de negocio y reportes."""


# ---------- Autenticación y roles ----------
def test_login_wrong_password(client):
    r = client.post("/api/auth/login", json={"username": "admin", "password": "mal"})
    assert r.status_code == 401


def test_protected_routes_require_token(client):
    assert client.get("/api/products").status_code == 401
    assert client.get("/api/products", headers={"Authorization": "Bearer basura"}).status_code == 401


def test_cashier_cannot_manage_catalog_or_reports(client, cashier, product):
    body = {k: product[k] for k in ("sku", "name", "category", "price_cents", "cost_cents", "stock")}
    assert client.post("/api/products", json=body, headers=cashier).status_code == 403
    assert client.delete(f"/api/products/{product['id']}", headers=cashier).status_code == 403
    assert client.get("/api/reports/summary", headers=cashier).status_code == 403
    assert client.get("/api/products", headers=cashier).status_code == 200  # sí puede consultar


# ---------- Catálogo ----------
def test_duplicate_sku_returns_409(client, admin, product):
    body = {k: product[k] for k in ("sku", "name", "category", "price_cents", "cost_cents", "stock")}
    assert client.post("/api/products", json=body, headers=admin).status_code == 409


def test_validation_rejects_negative_price(client, admin):
    body = {"sku": "NEG-1", "name": "x", "category": "x", "price_cents": -5, "cost_cents": 0, "stock": 0}
    assert client.post("/api/products", json=body, headers=admin).status_code == 422


def test_soft_delete_hides_product(client, admin, product):
    assert client.delete(f"/api/products/{product['id']}", headers=admin).status_code == 204
    ids = [p["id"] for p in client.get("/api/products", headers=admin).json()]
    assert product["id"] not in ids


# ---------- Ventas ----------
def test_sale_discounts_stock_and_computes_total(client, admin, cashier, product):
    r = client.post("/api/sales", headers=cashier,
                    json={"items": [{"product_id": product["id"], "quantity": 3}]})
    assert r.status_code == 201, r.text
    assert r.json()["total_cents"] == 3000
    stock = next(p["stock"] for p in client.get("/api/products", headers=admin).json()
                 if p["id"] == product["id"])
    assert stock == 7


def test_sale_merges_duplicate_lines(client, cashier, product):
    r = client.post("/api/sales", headers=cashier, json={"items": [
        {"product_id": product["id"], "quantity": 2}, {"product_id": product["id"], "quantity": 3}]})
    assert r.status_code == 201
    assert len(r.json()["items"]) == 1 and r.json()["items"][0]["quantity"] == 5


def test_insufficient_stock_is_atomic(client, admin, cashier, product):
    r = client.post("/api/sales", headers=cashier,
                    json={"items": [{"product_id": product["id"], "quantity": 99}]})
    assert r.status_code == 409
    stock = next(p["stock"] for p in client.get("/api/products", headers=admin).json()
                 if p["id"] == product["id"])
    assert stock == 10  # no se descontó nada


def test_sale_price_is_frozen_after_price_change(client, admin, cashier, product):
    sale = client.post("/api/sales", headers=cashier,
                       json={"items": [{"product_id": product["id"], "quantity": 1}]}).json()
    body = {**{k: product[k] for k in ("sku", "name", "category", "cost_cents", "stock", "min_stock")},
            "price_cents": 5000}
    assert client.put(f"/api/products/{product['id']}", json=body, headers=admin).status_code == 200
    sales = client.get("/api/sales", headers=admin).json()
    original = next(s for s in sales if s["id"] == sale["id"])
    assert original["items"][0]["unit_price_cents"] == 1000


def test_empty_or_invalid_sale_rejected(client, cashier):
    assert client.post("/api/sales", headers=cashier, json={"items": []}).status_code == 422
    r = client.post("/api/sales", headers=cashier, json={"items": [{"product_id": 999999, "quantity": 1}]})
    assert r.status_code == 404


def test_cashier_only_sees_own_sales(client, admin, cashier, product):
    client.post("/api/sales", headers=admin, json={"items": [{"product_id": product["id"], "quantity": 1}]})
    mine = client.get("/api/sales", headers=cashier).json()
    assert all(s["cashier"] == "caja" for s in mine)


# ---------- Reportes ----------
def test_reports_shape_and_low_stock(client, admin, product):
    s = client.get("/api/reports/summary", headers=admin).json()
    assert s["revenue_today_cents"] >= 0 and "low_stock_count" in s
    days = client.get("/api/reports/sales-by-day?days=7", headers=admin).json()
    assert len(days) == 7  # rellena días sin ventas
    assert client.get("/api/reports/top-products", headers=admin).status_code == 200
    assert client.get("/api/reports/by-category", headers=admin).status_code == 200
    low = client.get("/api/products/low-stock", headers=admin).json()
    assert all(p["stock"] <= p["min_stock"] for p in low)


def test_health_and_frontend_served(client):
    assert client.get("/api/health").json()["status"] == "ok"
    assert client.get("/").status_code == 200
