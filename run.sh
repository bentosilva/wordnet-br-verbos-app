#!/bin/bash
# 🚀 Quick Start Script - WordNet BR App
# Execute este script para rodar a aplicação

echo "🌐 WordNet Brasil - Quick Start"
echo "================================"

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado!"
    echo "📥 Instale em: https://www.python.org"
    exit 1
fi

echo "✅ Python 3 encontrado: $(python3 --version)"

# Verificar dependências
echo ""
echo "📦 Verificando Flask..."
python3 -c "import flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📥 Instalando Flask..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Erro ao instalar dependências"
        exit 1
    fi
fi
echo "✅ Flask instalado"

# Verificar/criar banco de dados
echo ""
echo "💾 Verificando banco de dados..."
if [ ! -f "wordnet.db" ]; then
    echo "⚠️  Banco não encontrado. Gerando..."
    python3 parser.py
    if [ $? -ne 0 ]; then
        echo "❌ Erro ao gerar banco de dados"
        exit 1
    fi
fi
echo "✅ Banco de dados pronto ($(du -h wordnet.db | cut -f1))"

# Iniciar aplicação
echo ""
echo "🚀 Iniciando aplicação..."
echo ""
echo "📱 Abra seu navegador em: http://localhost:5000"
echo ""
echo "⚡ Pressione CTRL+C para parar"
echo ""

python3 app.py
