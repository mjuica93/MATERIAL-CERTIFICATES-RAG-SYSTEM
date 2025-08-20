from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from flask_cors import CORS
import os
import json
import requests
import pdfplumber
import openpyxl
import pandas as pd
import xlsxwriter
import io
import base64
from datetime import datetime
from pathlib import Path
import tempfile
import zipfile
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

# Configuración
GITHUB_REPO_OWNER = os.getenv('GITHUB_REPO_OWNER', 'tu-usuario')
GITHUB_REPO_NAME = os.getenv('GITHUB_REPO_NAME', 'certificados-material')
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN', '')
GITHUB_BRANCH = os.getenv('GITHUB_BRANCH', 'main')

# URLs base para GitHub
GITHUB_API_BASE = f"https://api.github.com/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}"
GITHUB_RAW_BASE = f"https://raw.githubusercontent.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/{GITHUB_BRANCH}"

# Headers para GitHub API
GITHUB_HEADERS = {
    'Authorization': f'token {GITHUB_TOKEN}',
    'Accept': 'application/vnd.github.v3+json'
} if GITHUB_TOKEN else {}

# In-memory storage para Railway (se puede cambiar por base de datos)
documents_db = []
vector_index = {}

class GitHubDocumentManager:
    """Gestor de documentos en GitHub"""
    
    def __init__(self):
        self.base_path = "documents"
    
    def list_files(self, path="documents"):
        """Lista archivos en GitHub"""
        try:
            url = f"{GITHUB_API_BASE}/contents/{path}"
            response = requests.get(url, headers=GITHUB_HEADERS)
            
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error listing files: {e}")
            return []
    
    def get_file_content(self, file_path):
        """Obtiene contenido de archivo desde GitHub"""
        try:
            url = f"{GITHUB_RAW_BASE}/{file_path}"
            response = requests.get(url)
            
            if response.status_code == 200:
                return response.content
            return None
        except Exception as e:
            print(f"Error getting file content: {e}")
            return None
    
    def upload_file(self, file_content, file_path, commit_message="Upload document"):
        """Sube archivo a GitHub"""
        try:
            # Convertir contenido a base64
            content_b64 = base64.b64encode(file_content).decode('utf-8')
            
            # Verificar si el archivo existe
            url = f"{GITHUB_API_BASE}/contents/{file_path}"
            existing_response = requests.get(url, headers=GITHUB_HEADERS)
            
            data = {
                "message": commit_message,
                "content": content_b64,
                "branch": GITHUB_BRANCH
            }
            
            # Si existe, necesitamos el SHA
            if existing_response.status_code == 200:
                existing_data = existing_response.json()
                data["sha"] = existing_data["sha"]
            
            response = requests.put(url, json=data, headers=GITHUB_HEADERS)
            return response.status_code in [200, 201]
            
        except Exception as e:
            print(f"Error uploading file: {e}")
            return False
    
    def delete_file(self, file_path, commit_message="Delete document"):
        """Elimina archivo de GitHub"""
        try:
            url = f"{GITHUB_API_BASE}/contents/{file_path}"
            
            # Obtener SHA del archivo
            response = requests.get(url, headers=GITHUB_HEADERS)
            if response.status_code != 200:
                return False
            
            file_data = response.json()
            sha = file_data["sha"]
            
            data = {
                "message": commit_message,
                "sha": sha,
                "branch": GITHUB_BRANCH
            }
            
            delete_response = requests.delete(url, json=data, headers=GITHUB_HEADERS)
            return delete_response.status_code == 200
            
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False

class DocumentProcessor:
    """Procesador de documentos mejorado para Railway"""
    
    @staticmethod
    def extract_pdf_content(pdf_content):
        """Extrae contenido de PDF desde bytes"""
        try:
            with io.BytesIO(pdf_content) as pdf_file:
                with pdfplumber.open(pdf_file) as pdf:
                    text = ""
                    tables = []
                    
                    for page_num, page in enumerate(pdf.pages):
                        page_text = page.extract_text() or ""
                        text += page_text + "\n"
                        
                        # Extraer tablas
                        page_tables = page.extract_tables()
                        if page_tables:
                            for table in page_tables:
                                if table:
                                    tables.append({
                                        'page': page_num + 1,
                                        'data': table
                                    })
                    
                    return {
                        'text': text.strip(),
                        'page_count': len(pdf.pages),
                        'tables': tables,
                        'has_tables': len(tables) > 0
                    }
        except Exception as e:
            print(f"Error processing PDF: {e}")
            return {'text': '', 'page_count': 0, 'tables': [], 'has_tables': False}
    
    @staticmethod
    def extract_excel_content(excel_content):
        """Extrae contenido de Excel desde bytes"""
        try:
            with io.BytesIO(excel_content) as excel_file:
                excel_data = pd.read_excel(excel_file, sheet_name=None, header=None)
                
                full_text = ""
                sheets_info = {}
                
                for sheet_name, df in excel_data.items():
                    df = df.dropna(how='all').dropna(axis=1, how='all')
                    
                    content = ""
                    for _, row in df.iterrows():
                        row_text = " ".join([str(cell) for cell in row if pd.notna(cell)])
                        if row_text.strip():
                            content += row_text + "\n"
                    
                    sheets_info[sheet_name] = {
                        'content': content.strip(),
                        'rows': len(df),
                        'cols': len(df.columns)
                    }
                    full_text += f"[SHEET: {sheet_name}]\n{content}\n"
                
                return {
                    'text': full_text.strip(),
                    'sheets': sheets_info,
                    'sheet_count': len(excel_data)
                }
        except Exception as e:
            print(f"Error processing Excel: {e}")
            return {'text': '', 'sheets': {}, 'sheet_count': 0}

# Inicializar manager
github_manager = GitHubDocumentManager()

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/admin')
def admin():
    """Panel de administración"""
    return render_template('admin.html')

@app.route('/api/github-config')
def github_config():
    """Obtiene configuración de GitHub"""
    return jsonify({
        'repo_owner': GITHUB_REPO_OWNER,
        'repo_name': GITHUB_REPO_NAME,
        'has_token': bool(GITHUB_TOKEN),
        'branch': GITHUB_BRANCH
    })

@app.route('/api/documents')
def list_documents():
    """Lista documentos en GitHub"""
    try:
        files = github_manager.list_files()
        
        # Filtrar solo PDFs y Excel
        document_files = []
        for file_info in files:
            if file_info['type'] == 'file':
                name = file_info['name'].lower()
                if name.endswith(('.pdf', '.xlsx', '.xls')):
                    document_files.append({
                        'name': file_info['name'],
                        'path': file_info['path'],
                        'size': file_info['size'],
                        'download_url': file_info['download_url'],
                        'github_url': file_info['html_url'],
                        'type': 'PDF' if name.endswith('.pdf') else 'Excel'
                    })
        
        return jsonify({
            'files': document_files,
            'total': len(document_files)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload', methods=['POST'])
def upload_documents():
    """Sube documentos a GitHub"""
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        uploaded_files = []
        errors = []
        
        for file in files:
            if file.filename == '':
                continue
            
            filename = secure_filename(file.filename)
            if not filename.lower().endswith(('.pdf', '.xlsx', '.xls')):
                errors.append(f"{filename}: Only PDF and Excel files allowed")
                continue
            
            try:
                file_content = file.read()
                file_path = f"documents/{filename}"
                
                success = github_manager.upload_file(
                    file_content, 
                    file_path, 
                    f"Upload {filename}"
                )
                
                if success:
                    uploaded_files.append(filename)
                else:
                    errors.append(f"{filename}: Upload failed")
                    
            except Exception as e:
                errors.append(f"{filename}: {str(e)}")
        
        return jsonify({
            'uploaded': uploaded_files,
            'errors': errors,
            'total_uploaded': len(uploaded_files)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/process-documents', methods=['POST'])
def process_documents():
    """Procesa todos los documentos en GitHub"""
    try:
        files = github_manager.list_files()
        processed_docs = []
        
        for file_info in files:
            if file_info['type'] != 'file':
                continue
                
            filename = file_info['name'].lower()
            if not filename.endswith(('.pdf', '.xlsx', '.xls')):
                continue
            
            print(f"Processing: {file_info['name']}")
            
            # Obtener contenido del archivo
            file_content = github_manager.get_file_content(file_info['path'])
            if not file_content:
                continue
            
            # Procesar según tipo
            if filename.endswith('.pdf'):
                extracted_data = DocumentProcessor.extract_pdf_content(file_content)
                doc_type = 'PDF'
            else:
                extracted_data = DocumentProcessor.extract_excel_content(file_content)
                doc_type = 'Excel'
            
            # Crear documento
            doc = {
                'id': len(processed_docs),
                'file_name': file_info['name'],
                'file_path': file_info['path'],
                'github_url': file_info['html_url'],
                'download_url': file_info['download_url'],
                'file_size': file_info['size'],
                'document_type': doc_type,
                'content': extracted_data['text'],
                'processing_date': datetime.now().isoformat(),
                'metadata': extracted_data
            }
            
            # Extraer Identity Codes del nombre o contenido
            import re
            identity_codes = re.findall(r'PL\d{10}-\d{4}', doc['file_name'] + " " + doc['content'])
            doc['identity_codes'] = list(set(identity_codes))
            
            # Determinar proveedor del nombre del archivo o carpeta
            supplier = "Unknown"
            name_upper = file_info['path'].upper()
            if 'CHERO' in name_upper:
                supplier = "Chero Piping"
            elif 'CUNADO' in name_upper:
                supplier = "Cunado"
            elif 'CTA' in name_upper:
                supplier = "CTA"
            elif 'VIRGILIO' in name_upper:
                supplier = "Virgilio Cena"
            
            doc['supplier'] = supplier
            
            processed_docs.append(doc)
        
        # Guardar en memoria (en producción usar base de datos)
        global documents_db
        documents_db = processed_docs
        
        # Crear índice simple
        global vector_index
        vector_index = {}
        for doc in processed_docs:
            for code in doc['identity_codes']:
                if code not in vector_index:
                    vector_index[code] = []
                vector_index[code].append(doc['id'])
        
        return jsonify({
            'processed': len(processed_docs),
            'identity_codes': len(vector_index),
            'suppliers': len(set(doc['supplier'] for doc in processed_docs))
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/search')
def search_documents():
    """Busca documentos"""
    try:
        query = request.args.get('q', '')
        search_type = request.args.get('type', 'all')
        
        if not query or not documents_db:
            return jsonify({'results': [], 'total': 0})
        
        query_lower = query.lower()
        results = []
        
        for doc in documents_db:
            score = 0
            
            # Búsqueda por Identity Code
            if search_type in ['all', 'identity_code']:
                for code in doc['identity_codes']:
                    if query_lower in code.lower():
                        score += 10
            
            # Búsqueda por supplier
            if search_type in ['all', 'supplier']:
                if query_lower in doc['supplier'].lower():
                    score += 5
            
            # Búsqueda por contenido
            if search_type in ['all', 'keywords']:
                if query_lower in doc['content'].lower():
                    score += 2
            
            # Búsqueda por nombre de archivo
            if query_lower in doc['file_name'].lower():
                score += 3
            
            if score > 0:
                doc_copy = doc.copy()
                doc_copy['relevance_score'] = score
                doc_copy['content_preview'] = doc['content'][:300] + "..." if len(doc['content']) > 300 else doc['content']
                results.append(doc_copy)
        
        # Ordenar por relevancia
        results.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return jsonify({
            'results': results[:50],  # Limitar a 50 resultados
            'total': len(results)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/document/<int:doc_id>')
def get_document(doc_id):
    """Obtiene documento específico"""
    try:
        if doc_id >= len(documents_db):
            return jsonify({'error': 'Document not found'}), 404
        
        return jsonify(documents_db[doc_id])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats')
def get_stats():
    """Obtiene estadísticas"""
    try:
        if not documents_db:
            return jsonify({
                'total_documents': 0,
                'identity_codes_count': 0,
                'suppliers': {},
                'file_types': {}
            })
        
        suppliers = {}
        file_types = {}
        
        for doc in documents_db:
            supplier = doc['supplier']
            file_ext = '.' + doc['file_name'].split('.')[-1].lower()
            
            suppliers[supplier] = suppliers.get(supplier, 0) + 1
            file_types[file_ext] = file_types.get(file_ext, 0) + 1
        
        return jsonify({
            'total_documents': len(documents_db),
            'identity_codes_count': len(vector_index),
            'suppliers': suppliers,
            'file_types': file_types
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download-excel')
def download_excel():
    """Genera y descarga reporte Excel"""
    try:
        if not documents_db:
            return jsonify({'error': 'No documents processed'}), 400
        
        # Crear Excel en memoria
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        
        # Formato de headers
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1
        })
        
        # Hoja de resumen
        worksheet = workbook.add_worksheet('BOM_CrossReference')
        
        headers = [
            'Identity Code', 'Supplier', 'File Name', 'Type', 'Size (KB)',
            'GitHub URL', 'Processing Date'
        ]
        
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, header_format)
        
        # Datos
        row = 1
        for doc in documents_db:
            codes_str = "; ".join(doc['identity_codes'])
            
            worksheet.write(row, 0, codes_str)
            worksheet.write(row, 1, doc['supplier'])
            worksheet.write(row, 2, doc['file_name'])
            worksheet.write(row, 3, doc['document_type'])
            worksheet.write(row, 4, round(doc['file_size'] / 1024, 1))
            worksheet.write(row, 5, doc['github_url'])
            worksheet.write(row, 6, doc['processing_date'][:19])
            
            row += 1
        
        workbook.close()
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'certificados_bom_{datetime.now().strftime("%Y%m%d")}.xlsx'
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/open-github-file')
def open_github_file():
    """Redirige a archivo en GitHub"""
    file_path = request.args.get('path')
    if not file_path:
        return jsonify({'error': 'Path required'}), 400
    
    github_url = f"https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/blob/{GITHUB_BRANCH}/{file_path}"
    return redirect(github_url)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)