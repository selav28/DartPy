# DartPy
Aplicación para gestionar partidas de X01 y Cricket. Permite además hacer un tracking de estadísticas de jugadores y equipos de la asociación gallega de dardos.

# Dart Stats App

## Herramientas

- Python  
- VSCode  
- SQLite  
- Venv  
- FastAPI  
- Uvicorn  
- SQLAlchemy
- Selenium
- Jinja2

---

# Creación de la aplicación

## 1️⃣ Crear entorno virtual

Creamos el entorno virtual:

```bash
python -m venv venv
```

Activamos el entorno (Windows):

```bash
cd venv/Scripts
.\activate
```

---

## 2️⃣ Instalación de dependencias

Dentro del entorno virtual instalamos las siguientes dependencias:

### Dependencias principales

```bash
pip install fastapi uvicorn sqlalchemy
```

### Web scraping

```bash
pip install beautifulsoup4 requests
```

### Frontend (plantillas HTML)

```bash
pip install jinja2
```

### Automatización / Crawling

```bash
pip install selenium
```

### Gestión automática del driver del navegador

```bash
pip install webdriver-manager
```

### Soporte para formularios

```bash
pip install python-multipart
```

---

# Lanzar la aplicación

Ejecutar en terminal:

```bash
uvicorn app.main:app --reload
```

Abrir en el navegador:

```
http://127.0.0.1:8000
```
