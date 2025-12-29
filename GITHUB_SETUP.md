# 🚀 Guía para Subir Carbon Snapshot Console a GitHub

## 📋 Estado Actual
- ✅ Repositorio git inicializado
- ✅ Usuario git configurado (ignaciopineyro)
- ❌ Sin remote configurado
- ❌ Archivos sin commit

## 🔄 Proceso Completo

### PASO 1: Crear Repositorio en GitHub
1. Ve a https://github.com/new
2. Datos sugeridos:
   - **Repository name**: `carbon-snapshot-console`
   - **Description**: `Django REST API para tracking de huella de carbono con JWT y backoffice`
   - **Visibility**: Public/Private (tu elección)
   - **NO marcar**: "Add a README file" (ya tenemos uno)
   - **NO marcar**: "Add .gitignore" (ya tenemos uno)

### PASO 2: Preparar Archivos Locales

```bash
# Navegar al directorio del proyecto
cd /home/nacho/vemo-test

# Agregar todos los archivos al staging area
git add .

# Verificar qué archivos se van a commitear
git status

# Hacer el primer commit con mensaje descriptivo
git commit -m "Initial commit: Carbon Snapshot Console

- Django REST API for carbon footprint tracking
- JWT authentication with internal/public user types  
- Complete CRUD API for operations
- HTML dashboard for internal users
- Public API for external users
- 35 tests (unit + integration) passing
- Clean project structure"
```

### PASO 3: Conectar con GitHub

```bash
# Agregar remote origin (CAMBIAR por tu URL de GitHub)
git remote add origin https://github.com/ignaciopineyro/carbon-snapshot-console.git

# Verificar que el remote se agregó correctamente
git remote -v
```

### PASO 4: Subir a GitHub

```bash
# Cambiar nombre de rama a main (estándar actual)
git branch -M main

# Push inicial con tracking upstream
git push -u origin main
```

## 📁 Archivos que se Incluirán

**✅ INCLUIDOS (por .gitignore):**
- `README.md` - Documentación completa
- `requirements.txt` - Dependencias Python
- `manage.py` - Django management
- `pyproject.toml` - Configuración pytest
- `Makefile` - Comandos útiles
- `PRD_v1.3.md` - Documentación del proyecto
- `core/` - Aplicación principal
- `api/` - API interna
- `public_api/` - API pública  
- `dashboard/` - Backoffice HTML
- `tests/` - Suite de tests
- `carbon_snapshot/` - Configuración Django

**❌ EXCLUIDOS (por .gitignore):**
- `db.sqlite3` - Base de datos local
- `.env` - Variables de entorno
- `logs/` - Logs de desarrollo
- `__pycache__/` - Cache Python
- `*.pyc` - Archivos compilados

## 🔧 Comandos de Verificación Post-Push

```bash
# Ver el repositorio remoto
git remote get-url origin

# Ver el último commit
git log --oneline -1

# Verificar estado limpio
git status
```

## 🌟 Próximos Pasos Después del Push

1. **Configurar GitHub Actions** (opcional)
2. **Agregar badges** al README
3. **Configurar Issues/Projects** para TODOs
4. **Documentar deployment** para producción
5. **Configurar dependabot** para actualizaciones

## ❗ Importante

- Asegúrate de **NO subir archivos sensibles** (.env, db.sqlite3)
- El `.gitignore` ya está configurado correctamente
- **Cambia la URL** del remote por tu username real de GitHub
- Considera hacer el repositorio **privado** si contiene información sensible