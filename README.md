Kli Linux : sudo apt update && sudo apt install -y python3-venv python3-pip && python3 -m venv .venv && .venv/bin/pip install -q -r requirements-dev.txt && .venv/bin/python -m pytest -q && .venv/bin/pyinstaller --noconfirm --clean --onefile --name RetailPulse --add-data "app/static:app/static" --collect-submodules uvicorn --collect-submodules sqlalchemy.dialects.sqlite run.py && ./dist/RetailPulse

PowerShell : python -m venv .venv; .\.venv\Scripts\python -m pip install -q -r requirements-dev.txt; .\.venv\Scripts\python -m pytest -q; .\.venv\Scripts\pyinstaller --noconfirm --clean --onefile --name RetailPulse --add-data "app\static;app\static" --collect-submodules uvicorn --collect-submodules sqlalchemy.dialects.sqlite run.py; .\dist\RetailPulse.exe

CMD : python -m venv .venv && .venv\Scripts\python -m pip install -q -r requirements-dev.txt && .venv\Scripts\python -m pytest -q && .venv\Scripts\pyinstaller --noconfirm --clean --onefile --name RetailPulse --add-data "app\static;app\static" --collect-submodules uvicorn --collect-submodules sqlalchemy.dialects.sqlite run.py && dist\RetailPulse.exe

Ejecuta python run.py y se abre el navegador. Los usuarios demo son admin / admin123 y caja / caja123.
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/4543117a-3378-4e17-97b9-b303a9c1387d" />
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/33d2fc75-2160-44e8-bad7-2dc403daee38" />
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/8c6c6916-9a18-4e51-8cb9-c1ae9490495c" />
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/0cf9ba0f-6e59-4f31-aac9-025d1d629284" />
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/b97b1916-2c44-4427-ac0c-0df6f96cc027" />
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/ba6cda1a-ba2f-4a02-92e7-b899fb92ba1a" />
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/1c9b7624-d401-4119-a80e-860afe4d21ef" />
<img width="1366" height="768" alt="image" src="https://github.com/user-attachments/assets/b3a4dac3-4bd0-4f87-b6dc-8ea5e99ecf88" />
