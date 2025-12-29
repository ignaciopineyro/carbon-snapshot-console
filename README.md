# Carbon Snapshot Console

Una aplicación Django REST API para el seguimiento y cálculo de la huella de carbono de operaciones empresariales, con sistema de autenticación JWT, APIs diferenciadas para usuarios internos/públicos y **backoffice web completo**.

## Características Principales

- 🔐 **Autenticación JWT** con tipos de usuario (interno/público)
- 📊 **Cálculo automático de huella de carbono** por operación
- 🛡️ **APIs separadas** para usuarios internos y públicos
- 🖥️ **Backoffice HTML** con dashboard web para usuarios internos
- 📈 **Gestión completa de operaciones** (CRUD)
- 🧪 **Suite de tests** con pytest
- 📄 **Documentación de API** con Django REST Framework

## Quick Start

### Prerrequisitos

- Python 3.8+
- virtualenv o pyenv
- Git

### 1. Clonar y configurar el entorno

```bash
# Clonar el repositorio
git clone <repository-url>
cd carbon-snapshot-console

# Crear y activar entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Configurar la base de datos

```bash
# Aplicar migraciones
python manage.py migrate

# Crear datos de prueba (usuarios y operaciones)
python manage.py seed_data
```

> **Nota**: Si obtienes un error sobre `logs/django.log`, el directorio de logs se creará automáticamente. Si persiste el error, crea manualmente: `mkdir -p logs`

### 3. Ejecutar la aplicación

```bash
# Iniciar el servidor de desarrollo
python manage.py runserver

# La aplicación estará disponible en http://127.0.0.1:8000/
```

### 4. Datos de Prueba

El comando `seed_data` crea los siguientes usuarios de prueba:

#### Usuarios Internos
- **admin** / admin123 (Tipo: internal)
- **internal_user** / internal123 (Tipo: internal)

#### Usuarios Públicos  
- **public_user1** / public123 (Tipo: public)
- **public_user2** / public123 (Tipo: public)

También se crean 5 operaciones de ejemplo con diferentes tipos y cálculos de carbono.

## 🚀 Acceso Rápido al Sistema

### Dashboard Web (Backoffice)
```bash
# 1. Obtener token JWT para usuario interno (devuelve refresh y access token)
curl -X POST http://127.0.0.1:8000/auth/login/ \
-H "Content-Type: application/json" \
-d '{"username": "admin", "password": "admin123"}'

# 2. Acceder al dashboard web (reemplazar ACCESS_TOKEN)
http://127.0.0.1:8000/dashboard/operations/?token=ACCESS_TOKEN
```

### APIs REST
- **API Interna**: http://127.0.0.1:8000/api/operations/
- **API Pública**: http://127.0.0.1:8000/public/operations/

## Autenticación

### Obtener Token JWT
```bash
# Endpoint único para todos los usuarios
POST /auth/login/
Content-Type: application/json

{
    "username": "admin",
    "password": "admin123"
}

# Respuesta
{
    "refresh": "eyJ...",
    "access": "eyJ..."
}
```

## 🖥️ Backoffice Web (Dashboard)

### Acceso al Dashboard
**URL**: `http://127.0.0.1:8000/dashboard/operations/?token=JWT_TOKEN`

#### Funcionalidades:
- 📊 **Dashboard Principal**: Estadísticas generales y por tipo
- 📋 **Lista de Operaciones**: Todas las operaciones con filtros
- 🔍 **Detalle de Operación**: Vista completa de cada operación
- 🔐 **Seguridad JWT**: Solo usuarios internos
- 📱 **Responsive**: Funciona en desktop y móvil

#### Navegación:
- **Dashboard**: `/dashboard/operations/?token=TOKEN`
- **Detalle**: `/dashboard/operations/1/?token=TOKEN`

#### Screenshots de Funcionalidades:
- ✅ Tabla completa de operaciones
- ✅ Estadísticas en tiempo real
- ✅ Filtrado por tipos de actividad
- ✅ Navegación entre listado y detalle
- ✅ Links directos a APIs JSON

## API Endpoints

### API Interna (Solo usuarios internos)

**Base URL:** `/api/`

```bash
# Listar operaciones
GET /api/operations/
Authorization: Bearer <your-jwt-token>

# Crear operación
POST /api/operations/
Authorization: Bearer <your-jwt-token>
Content-Type: application/json

{
    "type": "transport",
    "amount": 2.5
}

# Obtener operación específica
GET /api/operations/{id}/
Authorization: Bearer <your-jwt-token>

# Actualizar operación
PUT /api/operations/{id}/
Authorization: Bearer <your-jwt-token>

# Eliminar operación
DELETE /api/operations/{id}/
Authorization: Bearer <your-jwt-token>
```

### API Pública (Solo usuarios públicos)

**Base URL:** `/public/`

```bash
# Crear operación pública (envía email de confirmación)
POST /public/operations/
Authorization: Bearer <your-jwt-token>
Content-Type: application/json

{
    "type": "energy",
    "amount": 150.0
}

# Listar mis operaciones
GET /public/my-operations/
Authorization: Bearer <your-jwt-token>
```

## Estructura del Proyecto

```
carbon_snapshot/
├── core/                     # 📦 Aplicación principal
│   ├── models.py            # User y Operation models
│   ├── services/            # OperationService (lógica de negocio)
│   ├── representations/     # Pydantic models para APIs
│   ├── permissions.py       # Permisos personalizados
│   └── management/commands/ # seed_data management command
├── api/                     # 🔒 API interna (usuarios internos)
│   ├── views.py            # OperationViewSet (CRUD completo)
│   ├── serializers.py      # DRF serializers
│   └── urls.py             # /api/ endpoints
├── public_api/              # 🌐 API pública (usuarios públicos) 
│   ├── views.py            # create_public_operation, my_operations
│   └── urls.py             # /public/ endpoints
├── dashboard/               # 🖥️ Backoffice HTML
│   ├── views.py            # JWTRequiredMixin, OperationListView
│   ├── templates/          # HTML templates responsivos
│   └── urls.py             # /dashboard/ URLs
├── tests/                   # 🧪 Suite de tests
│   ├── unit/               # 27 tests unitarios
│   ├── integration/        # 8 tests de integración
│   └── conftest.py         # Fixtures compartidas
└── carbon_snapshot/         # ⚙️ Configuración Django
    ├── settings.py         # Configuración principal
    ├── urls.py             # URL routing
    └── wsgi.py             # WSGI entry point
```

### Aplicaciones Django

- **`core`**: Modelos principales (User, Operation) y servicios de negocio
- **`api`**: REST API completa para usuarios internos con JWT
- **`public_api`**: API restringida para usuarios públicos con JWT 
- **`dashboard`**: Interfaz web HTML con autenticación JWT para backoffice
- **`tests`**: Tests unitarios e integración


## Testing

```bash
# Ejecutar todos los tests
pytest

# Tests específicos
pytest tests/test_operations.py
pytest tests/test_auth.py

# Tests por categoría
pytest tests/unit/          # Tests unitarios (27 tests)
pytest tests/integration/   # Tests de integración (8 tests)

# Tests en modo verbose
pytest -v

# Tests con salida corta en caso de fallo
pytest --tb=short
```

### Estado Actual de Tests ✅

- **35/35 tests PASSING (100%)**
- **Tests Unitarios**: 27 tests de `OperationService` con cobertura completa
- **Tests de Integración**: 8 tests end-to-end con base de datos real
- **Configuración**: Tests usando `@pytest.mark.django_db` para acceso a BD
- **Fixtures**: `conftest.py` con datos de prueba para operaciones

## Configuración Adicional

### Variables de Entorno

Crear un archivo `.env` (opcional):

```env
SECRET_KEY=tu-secret-key-aqui
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
```

### Configuración JWT

Los tokens JWT tienen una duración predeterminada de:
- **Access Token:** 5 minutos
- **Refresh Token:** 1 día

## 🎯 Estado del Proyecto

### ✅ **Funcionalidades Completadas**

- ✅ **Modelo de Datos**: User (interno/público) y Operation con UUID
- ✅ **API Interna JWT**: CRUD completo de operaciones para usuarios internos
- ✅ **API Pública JWT**: Crear y listar operaciones para usuarios públicos  
- ✅ **Autenticación**: JWT con separación de permisos por tipo de usuario
- ✅ **Backoffice HTML**: Dashboard web completo con autenticación JWT
- ✅ **Cálculo de Carbono**: Sistema local con factores por tipo de operación
- ✅ **Seed Data**: Management command para crear usuarios y operaciones de prueba
- ✅ **Testing**: Suite de tests con pytest
- ✅ **Seguridad**: Permisos diferenciados entre usuarios internos/públicos

### 📋 **TODOs Pendientes**

- [ ] **📧 Email de Confirmación** 
  - **Descripción**: Envío automático de email cuando usuario público crea operación
  - **Endpoint**: POST `/public/operations/` debe enviar email a `user_email`
  - **Contenido**: operation_id, type, amount, carbon_score
  - **Backend**: Django email (consola o SMTP)
  - **Estimación**: 45 minutos
  - **Archivos**: `core/services/email_service.py`, `public_api/views.py`, `settings.py`

- [ ] **📄 PDF de Comprobantes**
  - **Descripción**: Generar PDF descargable por operación
  - **Endpoint**: GET `/operations/<id>/receipt/` 
  - **Contenido**: Logo, operation_id, type, amount, carbon_score, user_email, fecha
  - **Librería**: ReportLab o WeasyPrint
  - **Estimación**: 60 minutos
  - **Archivos**: `core/services/pdf_service.py`, URL endpoint, template

- [ ] **🌐 API Externa para Cálculo de Carbono**
  - **Descripción**: Integración con Climatiq API o Carbon Interface
  - **Funcionalidad**: Cálculo real vs fórmula local actual
  - **Fallback**: Mantener cálculo local si API falla
  - **Variables**: API key en `.env`
  - **Estimación**: 90 minutos
  - **Archivos**: `core/services/carbon_calculator.py`, `settings.py`
