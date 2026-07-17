#!/usr/bin/env python3
"""
WordNet BR Web App - Flask Backend
API REST para buscar verbos e sinônimos
"""

from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__, static_folder='static', template_folder='static')

# Get database file path relative to this script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(SCRIPT_DIR, 'wordnet.db')

def get_db_connection():
    """Retorna conexão com banco de dados"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/api/categorias', methods=['GET'])
def get_categorias():
    """Retorna lista de todas as categorias semânticas"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
        SELECT DISTINCT tipo_semantico 
        FROM verbos 
        WHERE tipo_semantico IS NOT NULL
        ORDER BY tipo_semantico
        ''')
        
        categorias = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({'status': 'success', 'categorias': categorias})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search():
    """
    Busca verbos com múltiplos filtros
    
    Parâmetros:
    - q: termo de busca (chave ou sinônimo)
    - tipo: filtro por Tipo Semântico
    - modo: tipo de busca ('chave', 'sinonimo', 'glosa', 'tudo')
    """
    try:
        query = request.args.get('q', '').strip()
        tipo = request.args.get('tipo', '').strip()
        modo = request.args.get('modo', 'tudo').lower()
        limite = int(request.args.get('limite', 50))
        
        if not query and not tipo:
            return jsonify({
                'status': 'error',
                'message': 'Forneça um termo de busca (q) ou um tipo semântico'
            }), 400
        
        if len(query) > 100:
            query = query[:100]
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Constrói query SQL dinamicamente
        sql = '''
        SELECT DISTINCT v.id, v.chave, v.glosa, v.tipo_semantico, 
               v.ili_code, v.synset_en, v.exemplo_en
        FROM verbos v
        WHERE 1=1
        '''
        
        params = []
        
        # Filtro de tipo semântico
        if tipo:
            sql += ' AND v.tipo_semantico = ?'
            params.append(tipo)
        
        # Busca por termo
        if query:
            query_pattern = f'%{query}%'
            
            if modo == 'chave':
                sql += ' AND v.chave LIKE ?'
                params.append(query_pattern)
            elif modo == 'sinonimo':
                sql += ' AND v.id IN (SELECT verbo_id FROM sinonimos WHERE sinonimo LIKE ?)'
                params.append(query_pattern)
            elif modo == 'glosa':
                sql += ' AND v.glosa LIKE ?'
                params.append(query_pattern)
            else:  # 'tudo'
                sql += '''
                AND (v.chave LIKE ? 
                     OR v.glosa LIKE ? 
                     OR v.id IN (SELECT verbo_id FROM sinonimos WHERE sinonimo LIKE ?))
                '''
                params.extend([query_pattern, query_pattern, query_pattern])
        
        sql += f' ORDER BY v.chave LIMIT ?'
        params.append(limite)
        
        # Executa busca principal
        cursor.execute(sql, params)
        verbos = cursor.fetchall()
        
        # Enriquece resultado com sinônimos
        resultados = []
        for verbo in verbos:
            verbo_id = verbo['id']
            
            # Busca sinônimos
            cursor.execute('''
            SELECT sinonimo, exemplo_pt
            FROM sinonimos
            WHERE verbo_id = ?
            ORDER BY sinonimo
            ''', (verbo_id,))
            
            sinonimos = [
                {'sinonimo': row['sinonimo'], 'exemplo': row['exemplo_pt']}
                for row in cursor.fetchall()
            ]
            
            resultados.append({
                'id': verbo['id'],
                'chave': verbo['chave'],
                'glosa': verbo['glosa'],
                'tipo_semantico': verbo['tipo_semantico'],
                'ili_code': verbo['ili_code'],
                'synset_en': verbo['synset_en'],
                'exemplo_en': verbo['exemplo_en'],
                'sinonimos': sinonimos,
                'total_sinonimos': len(sinonimos)
            })
        
        conn.close()
        
        return jsonify({
            'status': 'success',
            'total': len(resultados),
            'resultados': resultados
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/sugestoes', methods=['GET'])
def sugestoes():
    """Retorna sugestões de autocomplete"""
    try:
        termo = request.args.get('termo', '').strip()
        tipo = request.args.get('tipo', 'chave')  # chave ou sinonimo
        limite = int(request.args.get('limite', 10))
        
        if len(termo) < 2:
            return jsonify({'sugestoes': []})
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if tipo == 'sinonimo':
            cursor.execute('''
            SELECT DISTINCT sinonimo
            FROM sinonimos
            WHERE sinonimo LIKE ?
            LIMIT ?
            ''', (f'{termo}%', limite))
        else:  # chave
            cursor.execute('''
            SELECT DISTINCT chave
            FROM verbos
            WHERE chave LIKE ?
            LIMIT ?
            ''', (f'{termo}%', limite))
        
        sugestoes_list = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({'sugestoes': sugestoes_list})
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def stats():
    """Retorna estatísticas do banco de dados"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM verbos')
        total_verbos = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM sinonimos')
        total_sinonimos = cursor.fetchone()[0]
        
        cursor.execute('''
        SELECT tipo_semantico, COUNT(*) as total
        FROM verbos
        GROUP BY tipo_semantico
        ORDER BY total DESC
        ''')
        
        categorias = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return jsonify({
            'status': 'success',
            'total_verbos': total_verbos,
            'total_sinonimos': total_sinonimos,
            'categorias': categorias
        })
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'status': 'error', 'message': 'Endpoint não encontrado'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'status': 'error', 'message': 'Erro interno do servidor'}), 500

if __name__ == '__main__':
    # Verifica se o banco de dados existe
    if not os.path.exists(DB_FILE):
        print("❌ Banco de dados não encontrado!")
        print(f"Execute primeiro: python parser.py")
        exit(1)
    
    print("✅ Banco de dados encontrado")
    print("🚀 Iniciando Flask app...")
    print("📱 Abra: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
