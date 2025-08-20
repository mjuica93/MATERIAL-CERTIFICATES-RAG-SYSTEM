#!/usr/bin/env python3
"""
Script para automatizar la configuración del repositorio GitHub
"""

import os
import requests
import json
import base64
from pathlib import Path

def create_github_repo(token, repo_name, description="Sistema RAG para certificados de material"):
    """Crea un repositorio en GitHub"""
    url = "https://api.github.com/user/repos"
    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json'
    }
    
    data = {
        "name": repo_name,
        "description": description,
        "private": False,
        "auto_init": True,
        "gitignore_template": "Python"
    }
    
    response = requests.post(url, headers=headers, json=data)
    
    if response.status_code == 201:
        repo_data = response.json()
        print(f"✅ Repositorio creado: {repo_data['html_url']}")
        return repo_data
    elif response.status_code == 422:
        print(f"⚠️  Repositorio '{repo_name}' ya existe")
        return {"full_name": f"OWNER/{repo_name}"}  # Placeholder
    else:
        print(f"❌ Error creando repositorio: {response.status_code}")
        print(response.text)
        return None

def upload_file_to_github(token, repo_full_name, file_path, github_path, commit_message):
    """Sube un archivo a GitHub"""
    url = f"https://api.github.com/repos/{repo_full_name}/contents/{github_path}"
    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json'
    }
    
    # Leer archivo y convertir a base64
    with open(file_path, 'rb') as f:
        content_b64 = base64.b64encode(f.read()).decode('utf-8')
    
    data = {
        "message": commit_message,
        "content": content_b64
    }
    
    response = requests.put(url, headers=headers, json=data)
    
    if response.status_code in [200, 201]:
        print(f"✅ Archivo subido: {github_path}")
        return True
    else:
        print(f"❌ Error subiendo {github_path}: {response.status_code}")
        return False

def setup_repository(github_token, repo_name="certificados-material"):
    """Configura completamente el repositorio"""
    
    print("🚀 Configurando repositorio GitHub para Railway...")
    
    # 1. Crear repositorio
    repo_data = create_github_repo(github_token, repo_name)
    if not repo_data:
        return False
    
    # Obtener información del usuario para el full_name
    user_response = requests.get(
        "https://api.github.com/user",
        headers={'Authorization': f'token {github_token}'}
    )
    
    if user_response.status_code == 200:
        username = user_response.json()['login']
        repo_full_name = f"{username}/{repo_name}"
    else:
        print("❌ Error obteniendo información del usuario")
        return False
    
    print(f"📂 Repositorio: {repo_full_name}")
    
    # 2. Archivos a subir (desde railway_deployment/)
    base_path = Path(__file__).parent
    
    files_to_upload = [
        ("app.py", "app.py", "Add main Flask application"),
        ("database.py", "database.py", "Add database manager"),
        ("requirements.txt", "requirements.txt", "Add Python dependencies"),
        ("Procfile", "Procfile", "Add Railway Procfile"),
        ("railway.json", "railway.json", "Add Railway configuration"),
        ("runtime.txt", "runtime.txt", "Add Python runtime version"),
        (".env.example", ".env.example", "Add environment variables example"),
        ("README.md", "README.md", "Add project documentation"),
        ("DESPLIEGUE_RAILWAY.md", "DESPLIEGUE_RAILWAY.md", "Add deployment guide"),
        ("templates/index.html", "templates/index.html", "Add main interface"),
        ("templates/admin.html", "templates/admin.html", "Add admin panel"),
    ]
    
    # 3. Subir archivos
    success_count = 0
    for local_path, github_path, commit_msg in files_to_upload:
        file_path = base_path / local_path
        if file_path.exists():
            if upload_file_to_github(github_token, repo_full_name, file_path, github_path, commit_msg):
                success_count += 1
        else:
            print(f"⚠️  Archivo no encontrado: {file_path}")
    
    # 4. Crear carpeta documents
    documents_readme = """# Documentos

Esta carpeta contiene los archivos PDF y Excel del proyecto.

## Estructura recomendada:

```
documents/
├── MTC_Chero_Piping_PL7500107587-0001.pdf
├── MTC_Cunado_PL7500107811-0001.pdf
├── Certificados_Material_A516.pdf
└── Especificaciones_Tuberia.xlsx
```

## Subir archivos:

1. Usar el panel de administración: `/admin`
2. Drag & drop de archivos PDF/Excel
3. Procesamiento automático

## Formatos soportados:

- **PDF**: Certificados, especificaciones, reportes
- **Excel**: Listas de materiales, trazabilidad (.xlsx, .xls)
"""
    
    # Crear README en carpeta documents
    documents_readme_b64 = base64.b64encode(documents_readme.encode('utf-8')).decode('utf-8')
    
    url = f"https://api.github.com/repos/{repo_full_name}/contents/documents/README.md"
    headers = {
        'Authorization': f'token {github_token}',
        'Accept': 'application/vnd.github.v3+json'
    }
    
    data = {
        "message": "Create documents folder with README",
        "content": documents_readme_b64
    }
    
    response = requests.put(url, headers=headers, json=data)
    if response.status_code in [200, 201]:
        print("✅ Carpeta documents/ creada")
        success_count += 1
    
    print(f"\n📊 Resumen:")
    print(f"✅ Archivos subidos: {success_count}")
    print(f"🔗 Repositorio: https://github.com/{repo_full_name}")
    print(f"📁 Documentos: https://github.com/{repo_full_name}/tree/main/documents")
    
    # 5. Mostrar próximos pasos
    print(f"\n🚀 Próximos pasos:")
    print(f"1. Ir a Railway: https://railway.app")
    print(f"2. Crear nuevo proyecto desde GitHub repo: {repo_full_name}")
    print(f"3. Configurar variables de entorno:")
    print(f"   GITHUB_REPO_OWNER={username}")
    print(f"   GITHUB_REPO_NAME={repo_name}")
    print(f"   GITHUB_TOKEN={github_token[:8]}...")
    print(f"4. Deploy y ir a: https://tu-app.up.railway.app/admin")
    
    return True

def main():
    """Función principal"""
    print("🔧 Configurador de Repositorio GitHub para Railway")
    print("="*50)
    
    # Solicitar token
    token = input("Ingresa tu GitHub Personal Access Token: ").strip()
    if not token.startswith('ghp_'):
        print("❌ Token inválido. Debe empezar con 'ghp_'")
        return
    
    # Solicitar nombre del repo
    repo_name = input("Nombre del repositorio [certificados-material]: ").strip()
    if not repo_name:
        repo_name = "certificados-material"
    
    # Configurar repositorio
    success = setup_repository(token, repo_name)
    
    if success:
        print("\n✅ ¡Configuración completada!")
        print("Ahora puedes desplegar en Railway siguiendo la guía DESPLIEGUE_RAILWAY.md")
    else:
        print("\n❌ Error en la configuración")

if __name__ == "__main__":
    main()