# PRD v1.3 – Carbon Snapshot Console (Django)
**Duración estimada:** ~1.5 horas (el alcance total excede el tiempo, se evalúa qué prioriza el candidato)  
**Contexto:** Documento entregado al candidato.

---

## 1. Objetivo general

Construir un prototipo llamado **Carbon Snapshot Console** que permita:

Uso sin AI:
- Registrar actividades que generan huella de carbono.
- Visualizar dichas actividades desde un **Backoffice Django**.
- Exponer una **mini app pública** (API pública) para que usuarios externos carguen sus datos.
- Proteger tanto la API pública como el Backoffice usando **JWT**.
- Enviar un **email de confirmación** a los usuarios que carguen datos vía la app pública.

Uso con AI:
- Descargar un **comprobante PDF** por actividad.
- Cargar **datos iniciales (seed)** para facilitar pruebas.

---

## 2. Funcionalidad mínima requerida

### 2.1 Modelo de datos

Modelo `Operation` con:

- `id` (id único)
- `operation_type` (string)
- `amount` (float > 0)
- `carbon_score` (float)
- `user_email` (string, opcional para BO, obligatorio para flujo público)
- `created_at` (DateTime)

Se puede agregar un modelo de `User` estándar Django o reutilizar `AbstractUser`.

---

### 2.2 API interna mínima (para BO / uso interno)

Endpoints requeridos:

#### POST `/api/operations/`
- Crea una operación.
- Calcula `carbon_score` usando:
  - fórmula local mínima, **o**
  - integración externa (si el candidato decide implementarla).
- Devuelve la operación creada.
- **Debe estar protegida por JWT**.

#### GET `/api/operations/`
- Devuelve la lista de operaciones registradas.
- **Debe estar protegida por JWT**.

Formato exacto del JSON: libre mientras sea razonable.

---

### 2.3 Backoffice Django

Se espera un backoffice simple (HTML):

#### A. Listado de operaciones
- Tabla con:
  - operation_id
  - type
  - amount
  - carbon_score
  - user_email
  - created_at
- Link a detalle de operación.

#### B. Detalle de operación
- Muestra datos de la operación.
- Botón / link **“Descargar PDF”**.

#### C. Seguridad del BO
- El acceso al BO debe requerir **JWT** válido (no hace falta integración con Django admin clásico).
- Se puede implementar:
  - Un endpoint de login que devuelva un JWT.
  - Middleware / decorator para validar el token.

No se requiere una UI de login compleja; puede ser sólo flujo API + pruebas con herramienta tipo curl/Postman.

---

### 2.4 Mini app pública (API pública)

Una API accesible para usuarios externos que:

1. Permita autenticación vía **JWT** para usuarios públicos.
2. Permita crear operaciones y dispare el envío de email de confirmación.

Flujo sugerido (puede simplificarse):

#### 1) Registro / login público (puede ser sólo login)
- Endpoint sugerido: `POST /public/auth/login/`  
  - Recibe credenciales simples (por ejemplo, email + password preseeded).
  - Devuelve un JWT para usar en llamadas subsecuentes.

#### 2) Crear operación pública
- Endpoint sugerido: `POST /public/operations/`
- Requiere JWT.
- Body con:
  - `type`
  - `amount`
  - `user_email` (puede coincidir con el del usuario autenticado)
- Calcula `carbon_score`.
- Persiste la operación.
- **Envía un email de “transacción recibida”** a `user_email`.
- Devuelve la operación creada.

No hace falta un listado público de todas las operaciones; con crear + email alcanza.

---

### 2.5 PDF de comprobante

Una URL (ejemplo: `/operations/<operation_id>/receipt/`) que:

- Genere un PDF descargable.
- Contenga:
  - Nombre del sistema: “Carbon Snapshot Console”
  - Fecha
  - operation_id
  - type
  - amount
  - carbon_score
  - user_email (si existe)

Librería de generación de PDF a elección.

---

## 3. Cálculo del carbon_score

### 3.1 Opción mínima (aceptada)
Usar una fórmula simple, por ejemplo:

```text
carbon_score = amount * 1.0
```

O una tabla de factores fija.

### 3.2 Opción avanzada (no obligatoria, pero valorada)
Usar una **API pública** como:

- Climatiq API  
- Carbon Interface  

Requisitos si decide hacerlo:
- La API key debe ir en variable de entorno.
- La llamada debe estar aislada en un módulo / servicio independiente.
- Se debe poder hacer fallback a fórmula local si la API falla.

---

## 4. Seguridad (JWT)

### 4.1 Requisitos

- Debe existir alguna forma de:
  - Generar JWT para usuarios internos (para BO / API interna).
  - Generar JWT para usuarios públicos (para mini app pública).
- No se exige un sistema de permisos complejo;
  - basta con distinguir conceptualmente “usuarios internos” vs “usuarios públicos” (por ejemplo, por flag o por tipo de usuario).

### 4.2 Implementación

- Se puede usar:
  - Una librería como `djangorestframework-simplejwt`, **o**
  - Una implementación manual simple (firmar/verificar tokens).
- El PRD no impone detalles de claims del JWT; queda a criterio del candidato.

---

## 5. Seed de datos iniciales

Debe existir una forma simple de cargar datos iniciales, por ejemplo:

- Un **management command** (`python manage.py seed_data`) que:
  - Cree uno o más usuarios internos.
  - Cree uno o más usuarios públicos.
  - Cree algunas operaciones de ejemplo.

Puede usarse también un fixture de Django (`loaddata`), siempre que esté documentado en el README.

---

## 6. Emails de transacción recibida

### 6.1 Requisitos

- Al crear una operación desde la **mini app pública** (`POST /public/operations/`), el sistema debe enviar un email de confirmación a `user_email`.

Contenido mínimo del email:

- Asunto: algo como “Transacción recibida – Carbon Snapshot Console”.
- Cuerpo: incluir `operation_id`, `type`, `amount`, `carbon_score`.

### 6.2 Implementación

- Se puede usar el backend de email de Django.
- Para el challenge, se acepta:
  - Backend de consola (emails impresos en consola) documentado en README.
  - O cualquier backend rápido de configurar.

No se exige configuración real de SMTP en ambiente productivo.

---

## 7. Requerimientos técnicos

- Python 3.x  
- Django 4.x+  
- API: Django REST Framework, Django Ninja o vistas Django  
- Base de datos: SQLite  
- JWT: librería a elección o implementación minimalista propia  
- Emails: backend de Django  
- PDF: librería a elección  
- Estructura ordenada (se valoran módulos de `services`, `integrations`, etc.)

---

## 8. Testing mínimo

- Al menos **1 test de integración** que:
  - Cree una operación vía API (puede ser interna o pública).
  - Verifique que se persiste correctamente.

Se valorará adicionalmente si:

- Testea el endpoint público.
- Mockea el envío de email.
- Mockea (o al menos contempla) la integración externa de carbono.

---

## 9. Documentación requerida

### README.md
Debe explicar:

- Cómo instalar dependencias.
- Cómo correr migraciones.
- Cómo correr el servidor.
- Cómo correr tests.
- Cómo ejecutar el seed de datos.
- Cómo obtener un JWT (interno y/o público).
- Cómo probar el envío de emails (consola o similar).
- Si implementó o no la API externa para `carbon_score`.

---

## 10. Notas sobre alcance y prioridades

El alcance completo **no está pensado para cumplirse al 100% en 1.5 horas**.  
Se espera que el candidato:

- Priorice qué implementar primero.
- Explique qué dejaría para después.
- Tome decisiones de diseño claras.
- Haga un uso estratégico de la IA y no un copy-paste ciego.

---

## 11. Fin del PRD
