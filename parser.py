#!/usr/bin/env python3
"""
WordNet BR Parser - Converte 6.912 arquivos .txt para banco de dados SQLite
"""

import os
import sqlite3
import re
from pathlib import Path

# Diretório com os arquivos
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get('WORDNET_DATA_DIR', os.path.join(SCRIPT_DIR, 'arquivos'))

# Database file path relative to this script
DB_FILE = os.path.join(SCRIPT_DIR, 'wordnet.db')

def create_database():
    """Cria tabelas SQLite"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Tabela principal de verbos
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS verbos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chave TEXT NOT NULL UNIQUE,
        glosa TEXT,
        tipo_semantico TEXT,
        ili_code TEXT,
        synset_en TEXT,
        exemplo_en TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Tabela de sinônimos com exemplos
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sinonimos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        verbo_id INTEGER NOT NULL,
        sinonimo TEXT NOT NULL,
        exemplo_pt TEXT,
        FOREIGN KEY (verbo_id) REFERENCES verbos(id)
    )
    ''')
    
    # Índices para performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_chave ON verbos(chave)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_tipo ON verbos(tipo_semantico)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_sinonimo ON sinonimos(sinonimo)')
    
    conn.commit()
    conn.close()
    print("✅ Banco de dados criado")

def parse_file(file_path):
    """
    Extrai dados de um arquivo .txt
    
    Formato esperado:
    Chave: VERBO
    Glosa: descrição
    Tipo Semantico: categoria
    {
      sinonimo1: "exemplo 1"
      sinonimo2: "exemplo 2"
    }
    Alinhamento
      ILI: código
      Synset: sinônimos_en
      Glosa/Exemplo: descrição_en
      Tipo Semantico: categoria
    """
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        data = {
            'chave': None,
            'glosa': None,
            'tipo_semantico': None,
            'sinonimos': {},  # {sinonimo: exemplo}
            'ili_code': None,
            'synset_en': None,
            'exemplo_en': None
        }
        
        # Extrai Chave
        match = re.search(r'Chave:\s*(.+?)$', content, re.MULTILINE)
        if match:
            data['chave'] = match.group(1).strip()
        
        # Extrai Glosa (primeira ocorrência, antes do Tipo Semantico)
        match = re.search(r'Glosa:\s*(.+?)(?=\n(?:Tipo Semantico|{))', content, re.MULTILINE | re.DOTALL)
        if match:
            data['glosa'] = match.group(1).strip()
        
        # Extrai Tipo Semantico (primeira ocorrência)
        match = re.search(r'Tipo Semantico:\s*(.+?)$', content, re.MULTILINE)
        if match:
            data['tipo_semantico'] = match.group(1).strip()
        
        # Extrai sinônimos dentro das chaves { }
        # Padrão: sinonimo: "exemplo" ou sinonimo: "exemplo com várias palavras"
        sinonimos_match = re.search(r'\{(.+?)\}', content, re.DOTALL)
        if sinonimos_match:
            sinonimos_block = sinonimos_match.group(1)
            # Procura por linhas com padrão: palavra: "texto"
            for line in sinonimos_block.split('\n'):
                line = line.strip()
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        sinonimo = parts[0].strip()
                        exemplo = parts[1].strip().strip('"')
                        if sinonimo and exemplo:
                            data['sinonimos'][sinonimo] = exemplo
        
        # Extrai ILI (Inter-Lingual Index)
        match = re.search(r'ILI:\s*(.+?)$', content, re.MULTILINE)
        if match:
            data['ili_code'] = match.group(1).strip()
        
        # Extrai Synset (sinônimos em inglês) - última ocorrência antes de Glosa/Exemplo
        match = re.search(r'Synset:\s*(.+?)(?=\n\s*Glosa/Exemplo)', content, re.MULTILINE | re.DOTALL)
        if match:
            data['synset_en'] = match.group(1).strip()
        
        # Extrai Glosa/Exemplo (seção de alinhamento)
        match = re.search(r'Glosa/Exemplo:\s*(.+?)(?=\n\s*Tipo Semantico|$)', content, re.MULTILINE | re.DOTALL)
        if match:
            data['exemplo_en'] = match.group(1).strip()
        
        return data if data['chave'] else None
        
    except Exception as e:
        print(f"❌ Erro ao processar {file_path}: {e}")
        return None

def import_data():
    """Importa todos os arquivos .txt para o banco SQLite"""
    if not os.path.isdir(DATA_DIR):
        print(f"⚠️ Diretório de dados não encontrado: {DATA_DIR}")
        if os.path.exists(DB_FILE):
            print("✅ Banco existente encontrado; pulando importação.")
            return
        raise FileNotFoundError("Nenhum banco existente foi encontrado e o diretório de dados não está disponível.")

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    count = 0
    skipped = 0
    total_synonyms = 0
    
    # Percorre todas as pastas verb.*
    for verb_folder in sorted(os.listdir(DATA_DIR)):
        folder_path = os.path.join(DATA_DIR, verb_folder)
        
        if not os.path.isdir(folder_path) or not verb_folder.startswith('verb.'):
            continue
        
        print(f"\n📂 Processando {verb_folder}...")
        
        # Percorre todos os arquivos .txt
        for file_name in sorted(os.listdir(folder_path)):
            if not file_name.endswith('.txt'):
                continue
            
            file_path = os.path.join(folder_path, file_name)
            data = parse_file(file_path)
            
            if not data or not data['chave']:
                skipped += 1
                continue
            
            try:
                # Insere verbo principal
                cursor.execute('''
                INSERT OR IGNORE INTO verbos 
                (chave, glosa, tipo_semantico, ili_code, synset_en, exemplo_en)
                VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    data['chave'],
                    data['glosa'],
                    data['tipo_semantico'],
                    data['ili_code'],
                    data['synset_en'],
                    data['exemplo_en']
                ))
                
                # Obtém ID do verbo
                verbo_id = cursor.lastrowid
                if verbo_id == 0:
                    # Verbo já existe, busca o ID
                    cursor.execute('SELECT id FROM verbos WHERE chave = ?', (data['chave'],))
                    result = cursor.fetchone()
                    if result:
                        verbo_id = result[0]
                
                # Insere sinônimos
                for sinonimo, exemplo in data['sinonimos'].items():
                    cursor.execute('''
                    INSERT INTO sinonimos (verbo_id, sinonimo, exemplo_pt)
                    VALUES (?, ?, ?)
                    ''', (verbo_id, sinonimo, exemplo))
                    total_synonyms += 1
                
                count += 1
                
                if count % 500 == 0:
                    print(f"   ✓ {count} verbos processados...")
                    
            except Exception as e:
                print(f"❌ Erro ao inserir {data['chave']}: {e}")
                skipped += 1
    
    conn.commit()
    conn.close()
    
    print(f"\n" + "="*50)
    print(f"✅ IMPORTAÇÃO COMPLETA!")
    print(f"   Verbos inseridos: {count}")
    print(f"   Sinônimos inseridos: {total_synonyms}")
    print(f"   Arquivos ignorados: {skipped}")
    print(f"="*50)

if __name__ == '__main__':
    print("🚀 Iniciando parser WordNet BR...")
    print(f"📁 Lendo arquivos de: {DATA_DIR}")
    print(f"💾 Salvando em: {DB_FILE}\n")
    
    create_database()
    import_data()
    
    print("\n✨ Pronto para usar!")
