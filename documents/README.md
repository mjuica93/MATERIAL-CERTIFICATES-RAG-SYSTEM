# 📁 Documentos - Certificados de Material

Esta carpeta contiene los archivos PDF y Excel del proyecto de certificados de material.

## 📋 **Estructura Recomendada**

```
documents/
├── MTC_Chero_Piping_PL7500107587-0001.pdf
├── MTC_Cunado_PL7500107811-0001.pdf
├── MTC_Virgilio_Cena_PL7500107591-0001.pdf
├── Certificados_Material_A516.pdf
├── Especificaciones_Tuberia.xlsx
└── Lista_Materiales_BOM.xlsx
```

## 📤 **Cómo Subir Archivos**

### **Opción 1: Panel de Administración (Recomendado)**
1. Ir a `/admin` en la aplicación web
2. Usar drag & drop para subir archivos
3. Procesamiento automático

### **Opción 2: GitHub Web Interface**
1. Clic en "Add file" → "Upload files"
2. Arrastrar PDFs y Excel a esta carpeta
3. Commit changes

### **Opción 3: Git Command Line**
```bash
# Copiar archivos a esta carpeta
cp /ruta/a/tus/pdfs/* documents/

# Commit y push
git add documents/
git commit -m "Add certificate documents"
git push origin main
```

## 🔧 **Formatos Soportados**

- **PDF**: Certificados MTC, especificaciones técnicas, reportes de calidad
- **Excel**: Listas de materiales, trazabilidad, BOM (.xlsx, .xls)

## 📊 **Convenciones de Nomenclatura**

### **PDFs de Certificados**
- `MTC_[Proveedor]_[Identity_Code].pdf`
- Ejemplo: `MTC_Chero_Piping_PL7500107587-0001.pdf`

### **Excel de Materiales**
- `[Tipo]_[Proyecto]_[Identity_Code].xlsx`
- Ejemplo: `BOM_Alba_PL7500107587-0001.xlsx`

## 🔍 **Identity Codes Esperados**

El sistema detecta automáticamente estos patrones:
- `PL7500107587-0001`
- `PL7500107811-0002` 
- `PL7500107864-0013`
- Y más...

## 📈 **Estadísticas Actuales**

Una vez subidos y procesados los documentos, verás:
- Total de archivos
- Códigos de identidad únicos
- Proveedores identificados
- Páginas totales procesadas

## 🚀 **Después de Subir**

1. **Procesar documentos** en `/admin`
2. **Verificar estadísticas** en dashboard
3. **Probar búsquedas** por Identity Code
4. **Generar reportes Excel** para BOM
5. **Abrir archivos** directamente desde GitHub

---

**📝 Nota**: Los archivos se almacenan de forma segura en GitHub con versionado automático.