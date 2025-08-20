# 🚀 Sistema RAG - Certificados de Material (Cloud Version)

Sistema completo de Retrieval-Augmented Generation para gestión de certificados de material en la nube, con despliegue en Railway y almacenamiento en GitHub.

## 🌟 **Características Principales**

- 📁 **Almacenamiento en GitHub**: PDFs y Excel versionados
- 🔍 **Búsqueda Inteligente**: Por Identity Code, proveedor, contenido
- 📊 **Reportes Excel**: Listos para integrar con BOM
- 🌐 **Interfaz Web Moderna**: Panel de usuario y administración
- ☁️ **Cloud Native**: Desplegado en Railway con escalabilidad automática
- 🔒 **Seguro**: Autenticación vía GitHub token

## 📋 **Stack Tecnológico**

- **Backend**: Flask + Python 3.11
- **Frontend**: Bootstrap 5 + JavaScript
- **Almacenamiento**: GitHub Repository
- **Base de Datos**: SQLite (Railway)
- **Despliegue**: Railway.app
- **Procesamiento**: pdfplumber + openpyxl

## 🚀 **Despliegue Rápido**

### 1. **Preparar GitHub**
```bash
# Crear repositorio en GitHub
# Generar Personal Access Token con permisos 'repo'
```

### 2. **Deploy en Railway**
[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template)

### 3. **Configurar Variables**
```env
GITHUB_REPO_OWNER=tu-usuario
GITHUB_REPO_NAME=certificados-material  
GITHUB_TOKEN=ghp_tu_token_aqui
```

### 4. **Acceder al Sistema**
- **Principal**: `https://tu-app.up.railway.app`
- **Admin**: `https://tu-app.up.railway.app/admin`

## 📖 **Guía de Uso**

### **Administrador**
1. Ir a `/admin`
2. Verificar conexión GitHub (badge verde)
3. Subir documentos PDF/Excel
4. Procesar documentos
5. Verificar estadísticas

### **Usuario Final**
1. Usar búsqueda inteligente
2. Filtrar por Identity Code, proveedor
3. Ver resultados con relevancia
4. Abrir archivos en GitHub
5. Descargar reportes Excel

## 🔧 **Funcionalidades**

### **🔍 Búsqueda Avanzada**
- **Identity Code**: `PL7500107587-0001`
- **Proveedor**: `Chero Piping`, `Cunado`
- **Inteligente**: Detección automática
- **Scoring**: Relevancia visual

### **📁 Gestión de Archivos**
- **Upload**: Drag & drop web interface
- **Storage**: GitHub con versionado
- **Access**: Apertura directa desde GitHub
- **Download**: Descarga directa

### **📊 Reportes**
- **Excel BOM-ready**: Listo para Bill of Materials
- **Estadísticas**: Por proveedor, tipo, código
- **Export**: Múltiples formatos

## 🛠️ **Desarrollo Local**

```bash
# Clonar repositorio
git clone https://github.com/tu-usuario/certificados-material.git
cd certificados-material

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables
cp .env.example .env
# Editar .env con tus valores

# Ejecutar
python app.py
```

## 📁 **Estructura del Proyecto**

```
certificados-material/
├── app.py                 # Aplicación Flask principal
├── database.py            # Gestor de base de datos
├── requirements.txt       # Dependencias Python
├── Procfile              # Railway deployment
├── railway.json          # Railway config
├── runtime.txt           # Python version
├── templates/
│   ├── index.html        # Interfaz principal
│   └── admin.html        # Panel administración
├── documents/            # PDFs y Excel (GitHub)
└── README.md
```

## 🔒 **Seguridad**

### **GitHub Token**
- Scope mínimo: `repo`
- Permisos: `contents:write`
- Rotación: Cada 90 días

### **Variables de Entorno**
```env
GITHUB_TOKEN=ghp_xxxxx    # Obligatorio
SECRET_KEY=tu-clave       # Recomendado
FLASK_ENV=production      # Producción
```

## 📈 **Escalabilidad**

### **Límites Actuales**
- **GitHub**: 1 GB por repositorio
- **Railway**: 512 MB RAM (plan gratuito)
- **Archivos**: 100 MB máximo cada uno

### **Escalabilidad Futura**
- PostgreSQL para metadatos
- AWS S3 para archivos grandes
- Redis para cache
- Kubernetes para múltiples instancias

## 🆘 **Troubleshooting**

### **Problemas Comunes**

**"Token requerido"**
```bash
# Verificar token en Railway variables
# Regenerar token en GitHub si expiró
```

**"No se procesan documentos"**
```bash
# Verificar archivos en /documents
# Ejecutar "Procesar Documentos" en admin
```

**"Búsqueda no funciona"**
```bash
# Procesar documentos primero
# Verificar contenido PDF/Excel
```

## 📞 **Soporte**

- **Issues**: GitHub Issues
- **Docs**: Ver `DESPLIEGUE_RAILWAY.md`
- **Logs**: Railway dashboard

## 📄 **Licencia**

MIT License - Ver archivo LICENSE

## 🙏 **Contribución**

1. Fork del proyecto
2. Crear feature branch
3. Commit cambios
4. Push al branch
5. Crear Pull Request

---

## ✅ **Estado del Proyecto**

- ✅ Despliegue en Railway
- ✅ Integración GitHub
- ✅ Panel administración
- ✅ Búsqueda inteligente
- ✅ Reportes Excel
- ✅ Interfaz responsive
- ✅ Documentación completa

**¡Sistema listo para producción!** 🚀

## 🔗 **Links Útiles**

- [Railway.app](https://railway.app)
- [GitHub API](https://docs.github.com/en/rest)
- [Flask Documentation](https://flask.palletsprojects.com)
- [Bootstrap 5](https://getbootstrap.com)

---

**Desarrollado para proyectos de prefabricación de tubería y gestión de certificados de material industrial.**