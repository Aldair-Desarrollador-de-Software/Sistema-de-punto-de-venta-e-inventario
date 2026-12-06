import os
import tempfile
from pathlib import Path

# Debe configurarse ANTES de importar la app.
_tmp = tempfile.mkdtemp()
os.environ["RETAILPULSE_DB"] = f"sqlite:///{(Path(_tmp) / 'test.db').as_posix()}"
os.environ["RETAILPULSE_SEED"] = "0"
os.environ["RETAILPULSE_SECRET"] = "test-secret-key-with-enough-length-1234567890"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:  # dispara lifespan: crea tablas y usuarios admin/caja
        yield c


def _login(client, username, password):
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="session")
def admin(client):
    return _login(client, "admin", "admin123")


@pytest.fixture(scope="session")
def cashier(client):
    return _login(client, "caja", "caja123")


@pytest.fixture()
def product(client, admin):
    import uuid

    body = {"sku": f"T-{uuid.uuid4().hex[:8]}", "name": "Producto de prueba", "category": "Test",
            "price_cents": 1000, "cost_cents": 600, "stock": 10, "min_stock": 3}
    r = client.post("/api/products", json=body, headers=admin)
    assert r.status_code == 201, r.text
    return r.json()
