# 🚀 DESPLIEGUE EN RAILWAY + GITHUB

## 📋 **RESUMEN DEL SISTEMA**

Sistema RAG completo para certificados de material con despliegue en la nube:
- **Frontend**: Interfaz web moderna con panel de administración
- **Backend**: Flask API con procesamiento de PDFs y Excel
- **Almacenamiento**: GitHub para archivos, SQLite para metadatos
- **Despliegue**: Railway con variables de entorno
- **Funcionalidades**: Upload, procesamiento, búsqueda y descarga

---

## 🔧 **CONFIGURACIÓN INICIAL**

### **1. Crear Repositorio en GitHub**

```bash
# Crear nuevo repositorio en GitHub
# Nombre sugerido: certificados-material
```

**Estructura del repositorio:**
```
certificados-material/
├── documents/           # Carpeta para PDFs y Excel
├── app.py              # Aplicación principal
├── database.py         # Gestor de base de datos
├── requirements.txt    # Dependencias Python
├── Procfile           # Configuración Railway
├── railway.json       # Configuración Railway
├── runtime.txt        # Versión Python
├── templates/
│   ├── index.html     # Interfaz principal
│   └── admin.html     # Panel administración
├── .gitignore
├── .env.example
└── README.md
```

### **2. Generar Token de GitHub**

1. **Ir a GitHub Settings**:
   - https://github.com/settings/tokens

2. **Crear Personal Access Token**:
   - Nombre: `RAG Certificados Material`
   - Scopes necesarios:
     - ✅ `repo` (acceso completo al repositorio)
     - ✅ `contents:write` (para subir archivos)

3. **Copiar el token** (empezará con `ghp_`)

---

## 🚀 **DESPLIEGUE EN RAILWAY**

### **1. Conectar con Railway**

1. **Ir a Railway**: https://railway.app
2. **Conectar cuenta GitHub**
3. **Crear nuevo proyecto**: "New Project" → "Deploy from GitHub repo"
4. **Seleccionar repositorio**: `certificados-material`

### **2. Configurar Variables de Entorno**

En Railway, ir a **Settings** → **Environment Variables**:

```env
# GitHub Configuration
GITHUB_REPO_OWNER=tu-usuario-github
GITHUB_REPO_NAME=certificados-material
GITHUB_TOKEN=ghp_tu_token_personal_aqui
GITHUB_BRANCH=main

# Flask Configuration
FLASK_ENV=production
SECRET_KEY=clave-secreta-super-segura-aqui

# Railway Configuration
PORT=5000

# Database (opcional)
USE_PERSISTENT_DB=false
```

### **3. Configurar Dominio (Opcional)**

1. **En Railway Settings**:
   - **Domains** → **Generate Domain**
   - Obtendrás algo como: `certificados-material-production.up.railway.app`

2. **Dominio personalizado** (opcional):
   - Agregar tu propio dominio
   - Configurar DNS CNAME

---

## 📁 **PREPARACIÓN DE ARCHIVOS**

### **1. Subir Archivos a GitHub**

**Opción A: Interface Web (Recomendado)**
- Usar el panel de administración en `/admin`
- Drag & drop de archivos PDF y Excel
- Upload automático a GitHub

**Opción B: Manual GitHub**
```bash
# Clonar repositorio
git clone https://github.com/tu-usuario/certificados-material.git
cd certificados-material

# Crear carpeta documents
mkdir documents

# Copiar archivos PDF/Excel a documents/
cp /ruta/a/tus/pdfs/* documents/

# Commit y push
git add documents/
git commit -m "Add certificate documents"
git push origin main
```

### **2. Estructura de Archivos Recomendada**

```
documents/
├── MTC_Chero_Piping_PL7500107587-0001.pdf
├── MTC_Cunado_PL7500107811-0001.pdf
├── Certificado_Material_A516.pdf
├── Especificaciones_Tuberia.xlsx
└── Lista_Materiales.xlsx
```

---

## 🔧 **USO DEL SISTEMA**

### **1. Acceso Principal**
- **URL**: `https://tu-app.up.railway.app`
- **Panel Admin**: `https://tu-app.up.railway.app/admin`

### **2. Flujo de Trabajo**

#### **A. Administrador (Primera vez)**
1. **Ir a `/admin`**
2. **Verificar conexión GitHub** (badge verde)
3. **Subir documentos** (drag & drop)
4. **Procesar documentos** (botón "Procesar Todos")
5. **Verificar estadísticas**

#### **B. Usuario Final**
1. **Ir a página principal** (`/`)
2. **Usar búsqueda avanzada**:
   - Por Identity Code (PL7500107587-0001)
   - Por Proveedor (Chero Piping, Cunado)
   - Por palabras clave
3. **Ver resultados** con scores de relevancia
4. **Abrir en GitHub** o descargar directamente
5. **Generar reportes Excel** para BOM

### **3. Funcionalidades Clave**

#### **🔍 Búsqueda Inteligente**
- **Detección automática** del tipo de búsqueda
- **Scoring de relevancia** con círculos amarillos
- **Preview de contenido** en los resultados
- **Filtros por tipo** (Identity Code, Proveedor, etc.)

#### **📁 Gestión de Archivos**
- **Ver en GitHub**: Abre archivo en GitHub viewer
- **Descargar directo**: Download desde GitHub
- **Detalles completos**: Modal con todo el contenido

#### **📊 Reportes Excel**
- **Generación automática** de reportes BOM-ready
- **Columnas organizadas** por Identity Code
- **Estadísticas completas** por proveedor

---

## 🛠️ **ADMINISTRACIÓN Y MANTENIMIENTO**

### **1. Actualizar Documentos**

**Agregar nuevos archivos:**
1. Ir a `/admin`
2. Subir nuevos PDFs/Excel
3. Procesar documentos
4. Sistema actualiza automáticamente

**Eliminar archivos:**
- Eliminar desde GitHub repositorio
- Reprocesar documentos en `/admin`

### **2. Monitoreo**

**Logs de Railway:**
```bash
# Ver logs en tiempo real
railway logs
```

**Estadísticas en Admin:**
- Total archivos GitHub
- Documentos procesados
- Identity Codes únicos
- Tamaño total en MB

### **3. Backup y Restauración**

**Backup automático:**
- Documentos en GitHub (versionado)
- Base de datos SQLite en Railway

**Restauración:**
- Re-deploy desde GitHub
- Reprocesar documentos

---

## 🔒 **SEGURIDAD Y CONFIGURACIÓN**

### **1. Variables de Entorno Críticas**

```env
# OBLIGATORIAS
GITHUB_TOKEN=ghp_xxxxxxxxxxxxx    # Token con permisos repo
GITHUB_REPO_OWNER=tu-usuario      # Tu usuario GitHub
GITHUB_REPO_NAME=certificados-material

# RECOMENDADAS
SECRET_KEY=clave-super-secreta     # Para sesiones Flask
FLASK_ENV=production              # Modo producción
```

### **2. Permisos GitHub**

**Token debe tener:**
- ✅ `repo` - Acceso completo al repositorio
- ✅ `contents:write` - Subir/modificar archivos
- ❌ No necesita otros permisos

### **3. Límites y Consideraciones**

**GitHub:**
- Archivos máx: 100 MB cada uno
- Repositorio máx: 1 GB (soft limit)
- API calls: 5000/hora con token

**Railway:**
- Memory: 512 MB (plan gratuito)
- Storage: Ephemeral (se reinicia)
- CPU: Compartido

---

## 📈 **ESCALABILIDAD Y MEJORAS**

### **1. Optimizaciones Futuras**

**Base de Datos Persistente:**
```env
# Activar SQLite persistente
USE_PERSISTENT_DB=true
DATABASE_PATH=/app/data/documents.db
```

**Storage Externo:**
- AWS S3 para archivos grandes
- PostgreSQL para metadatos
- Redis para cache

### **2. Funcionalidades Adicionales**

**Por implementar:**
- [ ] Autenticación de usuarios
- [ ] API REST completa
- [ ] Webhook para GitHub
- [ ] OCR para PDFs escaneados
- [ ] Embeddings semánticos
- [ ] Exportar a otros formatos

---

## 🆘 **TROUBLESHOOTING**

### **Problemas Comunes**

#### **1. Error "Token requerido"**
```
Solución:
1. Verificar GITHUB_TOKEN en Railway
2. Regenerar token en GitHub si expiró
3. Verificar permisos del token
```

#### **2. "No se pueden subir archivos"**
```
Solución:
1. Verificar token tiene permiso 'contents:write'
2. Verificar nombre repositorio correcto
3. Verificar rama (main vs master)
```

#### **3. "Documentos no se procesan"**
```
Solución:
1. Verificar archivos están en /documents
2. Verificar formato PDF/Excel válido
3. Ver logs en Railway para errores
```

#### **4. "Búsqueda no funciona"**
```
Solución:
1. Ejecutar "Procesar Documentos" en /admin
2. Verificar documentos tienen contenido
3. Verificar Identity Codes en archivos
```

### **Logs Útiles**

```bash
# Railway CLI
railway login
railway logs --tail

# Ver variables de entorno
railway variables

# Restart service
railway redeploy
```

---

## ✅ **CHECKLIST DE DESPLIEGUE**

### **Pre-despliegue**
- [ ] Repositorio GitHub creado
- [ ] Token GitHub generado con permisos
- [ ] Archivos PDF/Excel preparados
- [ ] Cuenta Railway configurada

### **Despliegue**
- [ ] Código subido a GitHub
- [ ] Proyecto Railway conectado
- [ ] Variables de entorno configuradas
- [ ] Primera build exitosa
- [ ] Dominio asignado

### **Post-despliegue**
- [ ] Panel admin accesible (`/admin`)
- [ ] Conexión GitHub verificada (badge verde)
- [ ] Archivos subidos vía admin panel
- [ ] Documentos procesados exitosamente
- [ ] Búsqueda funcionando correctamente
- [ ] Reportes Excel generándose

### **Validación Final**
- [ ] Búsqueda por Identity Code
- [ ] Apertura de archivos en GitHub
- [ ] Descarga directa funcional
- [ ] Estadísticas actualizándose
- [ ] Panel admin responsive

---

## 🌐 **URLS IMPORTANTES**

### **Sistema Desplegado**
- **Principal**: `https://tu-app.up.railway.app`
- **Admin**: `https://tu-app.up.railway.app/admin`
- **API Stats**: `https://tu-app.up.railway.app/api/stats`

### **GitHub**
- **Repositorio**: `https://github.com/tu-usuario/certificados-material`
- **Archivos**: `https://github.com/tu-usuario/certificados-material/tree/main/documents`

### **Railway**
- **Dashboard**: `https://railway.app/project/tu-proyecto`
- **Logs**: `https://railway.app/project/tu-proyecto/deployments`

---

## 🎯 **RESULTADO FINAL**

Sistema RAG completamente funcional en la nube con:
- ✅ **Upload de archivos** via web interface
- ✅ **Almacenamiento en GitHub** con versionado
- ✅ **Procesamiento automático** de PDFs y Excel
- ✅ **Búsqueda inteligente** con relevancia
- ✅ **Apertura directa** de archivos desde GitHub
- ✅ **Reportes Excel** para integración con BOM
- ✅ **Panel de administración** completo
- ✅ **Escalable y mantenible** en Railway

**¡Sistema listo para uso en producción!** 🚀