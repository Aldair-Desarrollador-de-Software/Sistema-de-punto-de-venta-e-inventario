# RetailPulse

Sistema de **punto de venta (POS) e inventario** para retail, con dashboard de ventas en tiempo real.
Pensado como proyecto de portafolio full stack: API REST, base de datos relacional, autenticación con roles, frontend, pruebas automatizadas, CI y empaquetado a `.exe`.

![stack](https://img.shields.io/badge/FastAPI-SQLAlchemy-7c83ff) ![tests](https://img.shields.io/badge/tests-14%20passing-34d399)

## Qué hace

| Módulo | Descripción |
|---|---|
| **Caja (POS)** | Búsqueda de productos, carrito, pago efectivo/tarjeta, ticket. Valida stock y descuenta inventario en una transacción atómica. |
| **Inventario** | CRUD de productos (solo admin), margen por producto, alertas de stock bajo, baja lógica que conserva el historial. |
| **Dashboard** | Ventas del día vs. ayer, utilidad bruta, ticket promedio, ventas por día, top productos y por categoría (solo admin). |
| **Ventas** | Historial con detalle de ticket. El cajero solo ve sus propias ventas. |
| **Seguridad** | Login con JWT, contraseñas con PBKDF2-SHA256 + sal, roles `admin` / `cajero`, protección contra XSS en el frontend. |

## Ejecutar en VS Code (Windows)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python run.py          # abre http://127.0.0.1:8000 automáticamente
pytest                 # corre las 14 pruebas
```

En VS Code: abre la carpeta, elige el intérprete `.venv` y usa **Run and Debug** (`F5`); ya vienen configuraciones en `.vscode/launch.json`.

- App: http://127.0.0.1:8000
- Documentación interactiva de la API (Swagger): http://127.0.0.1:8000/docs
- Usuarios demo: `admin / admin123` y `caja / caja123`

## Generar el `.exe` (Windows)

Doble clic en **`build_exe.bat`**. Al terminar tendrás `dist\RetailPulse.exe`.
Al ejecutarlo levanta el servidor local y abre el navegador. La base de datos se guarda en `%APPDATA%\RetailPulse`, no dentro del `.exe`, así que los datos persisten.

> Si no tienes Windows a la mano: sube el repo a GitHub; el workflow `.github/workflows/ci.yml` corre las pruebas y compila el `.exe` en un runner de Windows (descárgalo desde *Actions → Artifacts*).

## Arquitectura

```
app/
  main.py        # FastAPI, lifespan (crea tablas + seed), sirve el frontend
  config.py      # settings por variables de entorno, rutas compatibles con PyInstaller
  database.py    # engine SQLAlchemy 2.0, PRAGMA foreign_keys / WAL
  models.py      # User, Product, Sale, SaleItem
  schemas.py     # contratos Pydantic v2 (validación de entrada/salida)
  security.py    # hash de contraseñas + JWT
  deps.py        # dependencias de auth: current_user, admin_only
  routers/       # auth, products, sales, reports
  seed.py        # datos demo reproducibles (30 días de ventas)
  static/        # SPA en JS vanilla + gráficas SVG propias (sin CDN, funciona offline)
tests/           # pytest + TestClient: auth, permisos, reglas de negocio, reportes
```

## Decisiones técnicas (para explicar en entrevista)

1. **Dinero en centavos (`int`)**, nunca `float`: evita errores de redondeo (`0.1 + 0.2`).
2. **Venta atómica**: valida existencia y stock, descuenta inventario y guarda el ticket en una sola transacción. Si falta stock responde `409` y no se modifica nada (hay prueba que lo demuestra).
3. **Precio y costo congelados en `SaleItem`**: cambiar el precio hoy no altera el historial ni la utilidad de ventas pasadas.
4. **Baja lógica** de productos para no romper la integridad referencial del historial.
5. **Autorización por rol en el servidor** (no solo ocultando botones): el cajero recibe `403` en catálogo y reportes aunque llame a la API directamente.
6. **Login resistente a enumeración de usuarios**: se calcula el hash aunque el usuario no exista y se compara en tiempo constante.
7. **SQLite por defecto, portable a PostgreSQL** cambiando `RETAILPULSE_DB` (SQLAlchemy ORM, sin SQL específico del motor salvo `date()` en un reporte).
8. **Frontend sin framework ni CDN**: cero dependencias de red, escapado de HTML en todo dato dinámico, gráficas en SVG.

## Variables de entorno

| Variable | Default | Uso |
|---|---|---|
| `RETAILPULSE_DB` | SQLite en `%APPDATA%/RetailPulse` | URL de base de datos (p. ej. `postgresql+psycopg://...`) |
| `RETAILPULSE_SECRET` | generado y guardado una vez | Clave de firma JWT (**define una propia en producción**) |
| `RETAILPULSE_SEED` | `1` | `0` crea solo los usuarios, sin datos demo |
| `RETAILPULSE_TOKEN_MINUTES` | `480` | Vigencia del token |

## Próximos pasos (roadmap)

- Migraciones con Alembic y PostgreSQL con Docker Compose.
- Refresh tokens y cambio de contraseña obligatorio en el primer login.
- Devoluciones, descuentos y corte de caja.
- Exportar reportes a CSV/PDF.

## Cómo presentarlo en la entrevista (guion de 2 minutos)

1. *"Lo construí pensando en retail: caja, inventario y reportes."* Abre el dashboard.
2. Haz una venta en vivo y muestra cómo baja el stock y cómo aparece la alerta.
3. Entra como `caja` y muestra que no ve Inventario ni Dashboard (y que `/docs` devuelve `403`).
4. Abre `tests/test_api.py` y explica la prueba de venta atómica.
5. Cierra con 2 decisiones de la sección anterior y el roadmap.
