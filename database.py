import os
import json
import sqlite3
from datetime import datetime
from typing import List, Dict, Any
import tempfile

class DatabaseManager:
    """Gestor de base de datos para Railway (SQLite + archivos JSON)"""
    
    def __init__(self):
        # Para Railway, usar SQLite en memoria o archivo temporal
        self.use_persistent = os.getenv('USE_PERSISTENT_DB', 'false').lower() == 'true'
        
        if self.use_persistent:
            # En Railway con volumen persistente (opcional)
            db_path = os.getenv('DATABASE_PATH', '/app/data/documents.db')
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            self.db_path = db_path
        else:
            # Base de datos en memoria (se reinicia con cada deploy)
            self.db_path = ':memory:'
        
        self.init_database()
    
    def init_database(self):
        """Inicializa la base de datos"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    github_url TEXT,
                    download_url TEXT,
                    file_size INTEGER,
                    document_type TEXT,
                    supplier TEXT,
                    content TEXT,
                    identity_codes TEXT,  -- JSON array
                    metadata TEXT,        -- JSON object
                    processing_date TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS identity_codes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE NOT NULL,
                    document_count INTEGER DEFAULT 0,
                    suppliers TEXT,  -- JSON array
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Índices para mejorar búsquedas
            conn.execute('CREATE INDEX IF NOT EXISTS idx_file_name ON documents(file_name)')
            conn.execute('CREATE INDEX IF NOT EXISTS idx_supplier ON documents(supplier)')
            conn.execute('CREATE INDEX IF NOT EXISTS idx_document_type ON documents(document_type)')
            conn.execute('CREATE INDEX IF NOT EXISTS idx_identity_code ON identity_codes(code)')
            
            conn.commit()
    
    def save_document(self, doc: Dict[str, Any]) -> int:
        """Guarda un documento en la base de datos"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                INSERT INTO documents (
                    file_name, file_path, github_url, download_url, file_size,
                    document_type, supplier, content, identity_codes, metadata, processing_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                doc['file_name'],
                doc['file_path'],
                doc.get('github_url', ''),
                doc.get('download_url', ''),
                doc.get('file_size', 0),
                doc.get('document_type', ''),
                doc.get('supplier', ''),
                doc.get('content', ''),
                json.dumps(doc.get('identity_codes', [])),
                json.dumps(doc.get('metadata', {})),
                doc.get('processing_date', datetime.now().isoformat())
            ))
            
            doc_id = cursor.lastrowid
            
            # Actualizar índice de identity codes
            for code in doc.get('identity_codes', []):
                self._update_identity_code(code, doc.get('supplier', ''))
            
            return doc_id
    
    def _update_identity_code(self, code: str, supplier: str):
        """Actualiza el índice de identity codes"""
        with sqlite3.connect(self.db_path) as conn:
            # Verificar si existe
            cursor = conn.execute('SELECT id, suppliers FROM identity_codes WHERE code = ?', (code,))
            row = cursor.fetchone()
            
            if row:
                # Actualizar existente
                existing_suppliers = json.loads(row[1]) if row[1] else []
                if supplier not in existing_suppliers:
                    existing_suppliers.append(supplier)
                
                conn.execute('''
                    UPDATE identity_codes 
                    SET document_count = document_count + 1, suppliers = ?
                    WHERE code = ?
                ''', (json.dumps(existing_suppliers), code))
            else:
                # Crear nuevo
                conn.execute('''
                    INSERT INTO identity_codes (code, document_count, suppliers)
                    VALUES (?, 1, ?)
                ''', (code, json.dumps([supplier] if supplier else [])))
    
    def get_all_documents(self) -> List[Dict[str, Any]]:
        """Obtiene todos los documentos"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute('SELECT * FROM documents ORDER BY created_at DESC')
            
            documents = []
            for row in cursor.fetchall():
                doc = dict(row)
                doc['identity_codes'] = json.loads(doc['identity_codes']) if doc['identity_codes'] else []
                doc['metadata'] = json.loads(doc['metadata']) if doc['metadata'] else {}
                documents.append(doc)
            
            return documents
    
    def get_document_by_id(self, doc_id: int) -> Dict[str, Any]:
        """Obtiene un documento por ID"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute('SELECT * FROM documents WHERE id = ?', (doc_id,))
            row = cursor.fetchone()
            
            if row:
                doc = dict(row)
                doc['identity_codes'] = json.loads(doc['identity_codes']) if doc['identity_codes'] else []
                doc['metadata'] = json.loads(doc['metadata']) if doc['metadata'] else {}
                return doc
            
            return None
    
    def search_documents(self, query: str, search_type: str = 'all') -> List[Dict[str, Any]]:
        """Busca documentos"""
        query_lower = query.lower()
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            
            if search_type == 'identity_code':
                cursor = conn.execute('''
                    SELECT * FROM documents 
                    WHERE identity_codes LIKE ? OR file_name LIKE ?
                    ORDER BY created_at DESC
                ''', (f'%{query}%', f'%{query}%'))
            
            elif search_type == 'supplier':
                cursor = conn.execute('''
                    SELECT * FROM documents 
                    WHERE supplier LIKE ?
                    ORDER BY created_at DESC
                ''', (f'%{query}%',))
            
            else:  # all or keywords
                cursor = conn.execute('''
                    SELECT * FROM documents 
                    WHERE file_name LIKE ? OR supplier LIKE ? OR content LIKE ? OR identity_codes LIKE ?
                    ORDER BY created_at DESC
                ''', (f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%'))
            
            documents = []
            for row in cursor.fetchall():
                doc = dict(row)
                doc['identity_codes'] = json.loads(doc['identity_codes']) if doc['identity_codes'] else []
                doc['metadata'] = json.loads(doc['metadata']) if doc['metadata'] else {}
                
                # Calcular relevancia simple
                relevance = 0
                if query_lower in doc['file_name'].lower():
                    relevance += 3
                if query_lower in doc['supplier'].lower():
                    relevance += 2
                for code in doc['identity_codes']:
                    if query_lower in code.lower():
                        relevance += 5
                if query_lower in doc['content'].lower():
                    relevance += 1
                
                doc['relevance_score'] = relevance
                documents.append(doc)
            
            # Ordenar por relevancia
            return sorted(documents, key=lambda x: x['relevance_score'], reverse=True)
    
    def get_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas"""
        with sqlite3.connect(self.db_path) as conn:
            # Total documentos
            total_docs = conn.execute('SELECT COUNT(*) FROM documents').fetchone()[0]
            
            # Total identity codes
            total_codes = conn.execute('SELECT COUNT(*) FROM identity_codes').fetchone()[0]
            
            # Proveedores
            suppliers = conn.execute('SELECT supplier, COUNT(*) FROM documents GROUP BY supplier').fetchall()
            suppliers_dict = {row[0]: row[1] for row in suppliers}
            
            # Tipos de archivo
            file_types = conn.execute('SELECT document_type, COUNT(*) FROM documents GROUP BY document_type').fetchall()
            file_types_dict = {row[0]: row[1] for row in file_types}
            
            return {
                'total_documents': total_docs,
                'identity_codes_count': total_codes,
                'suppliers': suppliers_dict,
                'file_types': file_types_dict
            }
    
    def get_all_identity_codes(self) -> List[str]:
        """Obtiene todos los códigos de identidad"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('SELECT code FROM identity_codes ORDER BY code')
            return [row[0] for row in cursor.fetchall()]
    
    def clear_all_documents(self):
        """Limpia todos los documentos (útil para reprocesar)"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('DELETE FROM documents')
            conn.execute('DELETE FROM identity_codes')
            conn.commit()
    
    def backup_to_json(self, file_path: str):
        """Hace backup de la base de datos a JSON"""
        data = {
            'documents': self.get_all_documents(),
            'export_date': datetime.now().isoformat(),
            'stats': self.get_stats()
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def restore_from_json(self, file_path: str):
        """Restaura la base de datos desde JSON"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.clear_all_documents()
        
        for doc in data['documents']:
            self.save_document(doc)

# Instancia global
db_manager = DatabaseManager()