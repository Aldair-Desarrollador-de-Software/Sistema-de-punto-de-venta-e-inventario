# 🛒 RetailPulse: Sistema de punto de venta e inventario

Aplicación web de **punto de venta (POS) e inventario** escrita en **Python**. Se ejecuta en tu computador, abre el navegador automáticamente y guarda los datos en una base de datos **SQLite**. También puede empaquetarse como un ejecutable único con **PyInstaller**.

> ✏️ **Nota:** ajusta las secciones marcadas con `TODO` según las funciones reales de tu sistema.

---

## 📸 Capturas de pantalla

<p align="center">
  <img src="https://github.com/user-attachments/assets/4543117a-3378-4e17-97b9-b303a9c1387d" width="48%" alt="Captura 1">
  <img src="https://github.com/user-attachments/assets/33d2fc75-2160-44e8-bad7-2dc403daee38" width="48%" alt="Captura 2">
</p>
<p align="center">
  <img src="https://github.com/user-attachments/assets/8c6c6916-9a18-4e51-8cb9-c1ae9490495c" width="48%" alt="Captura 3">
  <img src="https://github.com/user-attachments/assets/0cf9ba0f-6e59-4f31-aac9-025d1d629284" width="48%" alt="Captura 4">
</p>
<p align="center">
  <img src="https://github.com/user-attachments/assets/b97b1916-2c44-4427-ac0c-0df6f96cc027" width="48%" alt="Captura 5">
  <img src="https://github.com/user-attachments/assets/ba6cda1a-ba2f-4a02-92e7-b899fb92ba1a" width="48%" alt="Captura 6">
</p>
<p align="center">
  <img src="https://github.com/user-attachments/assets/1c9b7624-d401-4119-a80e-860afe4d21ef" width="48%" alt="Captura 7">
  <img src="https://github.com/user-attachments/assets/b3a4dac3-4bd0-4f87-b6dc-8ea5e99ecf88" width="48%" alt="Captura 8">
</p>

---

## ✨ Características

- 🧾 Punto de venta (caja) para registrar ventas (TODO: confirmar)
- 📦 Control de inventario de productos (TODO: confirmar)
- 👥 Usuarios con distintos roles: administrador y cajero
- 🗄️ Base de datos local SQLite, sin instalar un servidor aparte
- 🌐 Interfaz web que se abre sola en el navegador
- 📦 Se puede empaquetar como un solo ejecutable (`RetailPulse` / `RetailPulse.exe`)
- ✅ Pruebas automáticas con `pytest`

---

## 📁 Contenido del repositorio

| Elemento | Descripción |
|---|---|
| `RetailPulse/` | Código fuente del proyecto |
| `RetailPulse.zip` | El mismo proyecto comprimido, listo para descargar |
| `README.md` | Este documento |

---

## 📋 Requisitos

- **Python 3.10 o superior** (TODO: confirmar versión mínima)
- `pip` y el módulo `venv`
- Un navegador web
- Conexión a Internet solo para instalar las dependencias la primera vez

---

## 🚀 Ejecución rápida

1. Descarga y descomprime `RetailPulse.zip` (o clona el repositorio).
2. Entra a la carpeta del proyecto.
3. Crea un entorno virtual e instala las dependencias (ver comandos abajo).
4. Ejecuta:

   ```bash
   python run.py
   ```

   Se abre el navegador con el sistema.

### 🔑 Usuarios de demostración

| Rol | Usuario | Contraseña |
|---|---|---|
| Administrador | `admin` | `admin123` |
| Caja | `caja` | `caja123` |

> ⚠️ Son credenciales de demostración. **Cámbialas antes de usar el sistema con datos reales.**

---

## 🛠️ Probar y generar el ejecutable

Estos comandos hacen todo en un solo paso: crean el entorno virtual, instalan las dependencias, ejecutan las pruebas, generan el ejecutable con PyInstaller y lo abren.

### 🐧 Kali Linux / Linux

```bash
sudo apt update && sudo apt install -y python3-venv python3-pip \
&& python3 -m venv .venv \
&& .venv/bin/pip install -q -r requirements-dev.txt \
&& .venv/bin/python -m pytest -q \
&& .venv/bin/pyinstaller --noconfirm --clean --onefile --name RetailPulse \
   --add-data "app/static:app/static" \
   --collect-submodules uvicorn \
   --collect-submodules sqlalchemy.dialects.sqlite run.py \
&& ./dist/RetailPulse
```

### 🪟 Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -q -r requirements-dev.txt
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\pyinstaller --noconfirm --clean --onefile --name RetailPulse --add-data "app\static;app\static" --collect-submodules uvicorn --collect-submodules sqlalchemy.dialects.sqlite run.py
.\dist\RetailPulse.exe
```

### 🪟 Windows (CMD)

```bat
python -m venv .venv && .venv\Scripts\python -m pip install -q -r requirements-dev.txt && .venv\Scripts\python -m pytest -q && .venv\Scripts\pyinstaller --noconfirm --clean --onefile --name RetailPulse --add-data "app\static;app\static" --collect-submodules uvicorn --collect-submodules sqlalchemy.dialects.sqlite run.py && dist\RetailPulse.exe
```

El ejecutable queda en la carpeta `dist/`.

---

## 🧰 Tecnologías

- Python
- Servidor **uvicorn**
- **SQLAlchemy** con **SQLite**
- **pytest** (pruebas)
- **PyInstaller** (empaquetado)
- Framework web: (TODO: indicar cuál, por ejemplo FastAPI)
- Interfaz: HTML/CSS/JavaScript en `app/static`

---

## 🧩 Solución de problemas

| Problema | Posible solución |
|---|---|
| `python` no se reconoce | Instala Python y marca **Add Python to PATH**, o usa `python3` |
| Falla la instalación de dependencias | Verifica tu conexión y que `requirements-dev.txt` esté en la carpeta |
| Fallan las pruebas | Revisa el mensaje de `pytest` antes de generar el ejecutable |
| El navegador no se abre | Abre manualmente la dirección que muestra la consola (TODO: indicar, por ejemplo `http://127.0.0.1:8000`) |
| Windows bloquea el `.exe` | Es normal con ejecutables nuevos; permite la ejecución si confías en el archivo |

---

## 🤝 Contribuciones

Haz un *fork*, crea una rama con tu mejora y abre un *Pull Request*.

---

## 👤 Autor

**Aldair** – Desarrollador de Software
GitHub: [@Aldair-Desarrollador-de-Software](https://github.com/Aldair-Desarrollador-de-Software)

---

## 📄 Licencia

Este proyecto aún no tiene licencia definida. (TODO: agregar, por ejemplo MIT)
