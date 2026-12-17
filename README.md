<div align="center">

# 👨‍🍳 KITCHAN

**Más que pedidos, experiencias**

[![Pipeline de Calidad](https://github.com/Isaaidk/KITCHAN/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Isaaidk/KITCHAN/actions/workflows/ci.yml)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white) ![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=white) ![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white) ![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

[Tecnologías](#-tecnologías) · [Arquitectura](#-arquitectura) · [Puesta en marcha](#-puesta-en-marcha) · [Demo](#-demo) · [Pruebas](#-pruebas) · [Roles](#-roles)

</div>

---

Panel de cocina para cafeterías y restaurantes (hoy, **Vangalia**). Centraliza en una sola cola, en tiempo real, los pedidos de Uber Eats, Rappi y WhatsApp, y ofrece un dashboard y analíticas para el administrador.

| Carpeta | Qué es |
|---|---|
| `kitchan-backend/` | API en FastAPI con PostgreSQL y Redis |
| `frontend/` | Aplicación web en React, TypeScript y Vite |
| `Whatsapp/kitchan-wa-local/` | Bot de pedidos por WhatsApp, con su menú e inventario |

## 🧰 Tecnologías

| Área | Herramientas |
|---|---|
| **Backend** | ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white) ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white) ![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white) ![Alembic](https://img.shields.io/badge/Alembic-6BA81E?style=for-the-badge) ![Uvicorn](https://img.shields.io/badge/Uvicorn-499848?style=for-the-badge) ![JWT](https://img.shields.io/badge/JWT-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white) ![WebSockets](https://img.shields.io/badge/WebSockets-010101?style=for-the-badge) |
| **Frontend** | ![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=white) ![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white) ![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white) ![React Router](https://img.shields.io/badge/React_Router-CA4245?style=for-the-badge&logo=reactrouter&logoColor=white) ![Zustand](https://img.shields.io/badge/Zustand-453F39?style=for-the-badge) ![Recharts](https://img.shields.io/badge/Recharts-22B5BF?style=for-the-badge) ![Axios](https://img.shields.io/badge/Axios-5A29E4?style=for-the-badge&logo=axios&logoColor=white) ![CSS Modules](https://img.shields.io/badge/CSS_Modules-1572B6?style=for-the-badge) |
| **Datos** | ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white) ![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white) |
| **Integraciones** | ![Uber Eats](https://img.shields.io/badge/Uber_Eats-06C167?style=for-the-badge&logo=ubereats&logoColor=white) ![Rappi](https://img.shields.io/badge/Rappi-FF441F?style=for-the-badge) ![WhatsApp Cloud API](https://img.shields.io/badge/WhatsApp_Cloud_API-25D366?style=for-the-badge&logo=whatsapp&logoColor=white) ![Gemini](https://img.shields.io/badge/Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white) ![Odoo](https://img.shields.io/badge/Odoo-714B67?style=for-the-badge&logo=odoo&logoColor=white) |
| **Reportes** | ![Excel · openpyxl](https://img.shields.io/badge/Excel_·_openpyxl-217346?style=for-the-badge) ![PDF · ReportLab](https://img.shields.io/badge/PDF_·_ReportLab-B30B00?style=for-the-badge) |
| **Infraestructura y calidad** | ![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white) ![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white) ![ngrok](https://img.shields.io/badge/ngrok-1F1E37?style=for-the-badge&logo=ngrok&logoColor=white) ![Cloudflare Tunnel](https://img.shields.io/badge/Cloudflare_Tunnel-F38020?style=for-the-badge&logo=cloudflare&logoColor=white) ![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white) ![Black](https://img.shields.io/badge/Black-000000?style=for-the-badge) ![Flake8](https://img.shields.io/badge/Flake8-3A6EA5?style=for-the-badge) ![Bandit](https://img.shields.io/badge/Bandit-F4C430?style=for-the-badge) |

## 🏗 Arquitectura

```mermaid
flowchart LR
    UE[Uber Eats] -- webhook --> API
    RA[Rappi] -- webhook --> API
    CL[Cliente en WhatsApp] --> BOT[Bot de WhatsApp<br/>FastAPI + SQLite + Gemini]
    BOT -- webhook firmado --> API
    API[API FastAPI<br/>arquitectura hexagonal] --> PG[(PostgreSQL)]
    API --> RD[(Redis)]
    API --> OD[Odoo]
    API -- WebSocket --> WEB[Panel React]
```

## 🚀 Puesta en marcha

Necesitas Docker, Python 3.13 y Node.js.

### 1. Base de datos y Redis

```bash
cd kitchan-backend
docker compose up -d
```

### 2. Configuración

Copia `.env.example` a `.env` y completa los valores (el archivo `.env` real no se sube al repositorio).

### 3. Dependencias del backend

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Migraciones de la base de datos

```bash
alembic upgrade head
```

> **Este paso es obligatorio y hay que repetirlo después de cada `git pull`** que traiga archivos nuevos en `kitchan-backend/alembic/versions/`.
> Si la base de datos queda desactualizada, las consultas de pedidos fallan y el **Dashboard**, la **Cola de pedidos** y el **Historial** muestran un mensaje de error de conexión aunque el servidor esté encendido.
> Para ver en qué versión está tu base: `alembic current` (debe decir `(head)`).

### 5. Backend

```bash
python -m uvicorn src.kitchan.main:app --host 127.0.0.1 --port 8000
```

### 6. Frontend

```bash
cd frontend
npm install
npm run dev
```

La aplicación queda en <http://localhost:5173>.

## 🎬 Demo

`kitchan-backend/scripts/demo/iniciar_demo.cmd` levanta todo lo necesario para la demo (Docker, backend, frontend y ngrok) y **aplica las migraciones pendientes** antes de arrancar el backend. El paso a paso está en [`GUION_DEMO.md`](kitchan-backend/scripts/demo/GUION_DEMO.md); para cerrar todo usa `detener_demo.cmd`.

## 🧪 Pruebas

```bash
cd kitchan-backend
python -m pytest
```

## ⚙ Configuración útil

| Variable | Para qué sirve |
|---|---|
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | Cuenta de correo desde la que salen los códigos de "¿Olvidaste tu contraseña?". Con Gmail: `smtp.gmail.com`, puerto `587` y una contraseña de aplicación. Si `SMTP_HOST` queda vacío, el código no se envía: aparece en la consola del backend (solo para desarrollo). |
| `KITCHAN_ZONA_HORARIA` | Zona horaria del restaurante (por defecto `America/Guayaquil`). Define qué es "hoy" y las horas pico del dashboard; los pedidos se guardan en UTC. |

## 👥 Roles

- **Administrador:** Dashboard, Analíticas, Cola de pedidos, Historial, Usuarios e Integraciones.
- **Operador:** Cola de pedidos e Historial.
