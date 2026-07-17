# 🌐 WordNet Brasil - Aplicação Web

Uma aplicação web moderna para buscar e explorar verbos do WordNet Brasil (6.912 verbos) com suas definições, sinônimos e alinhamento com Princeton WordNet.

## 📋 Características

✅ **6.912 verbos únicos** distribuídos em 15 categorias semânticas  
✅ **Busca rápida** por verbo, sinônimo ou descrição  
✅ **Filtros por categoria semântica** (verb.motion, verb.emotion, etc)  
✅ **Autocomplete** enquanto você digita  
✅ **Interface moderna e responsiva** funciona em mobile  
✅ **Alinhamento Princeton WordNet** com sinônimos em inglês  
✅ **Exemplos de uso** retirados de corpus linguístico

## 🚀 Início Rápido

### 1️⃣ Requisitos

- Python 3.7+
- pip

### 2️⃣ Instalação

```bash
# Clone ou baixe o projeto
cd wordnet_app

# Instale as dependências
pip install -r requirements.txt

# Execute o parser para popular o banco de dados (primeira vez)
python parser.py

# Inicie o servidor Flask
python app.py
```

### 3️⃣ Acesse a aplicação

Abra seu navegador e vá para:

```
http://localhost:5000
```

## 📁 Estrutura do Projeto

```
wordnet_app/
├── app.py                 # Flask backend com API REST
├── parser.py              # Script para parsing dos 6.912 arquivos .txt
├── requirements.txt       # Dependências Python
├── wordnet.db             # Banco SQLite (gerado pelo parser)
├── static/
│   ├── index.html         # Interface HTML
│   ├── style.css          # Estilos CSS
│   └── script.js          # JavaScript frontend
└── README.md              # Este arquivo
```

## 🔍 Como Usar

### Busca Simples

1. Digite um verbo (ex: "CORTAR", "PARTIR")
2. Clique em "Buscar" ou pressione Enter
3. Veja todos os sinônimos e exemplos

### Filtrar por Categoria

1. Selecione uma categoria na dropdown (ex: "verb.motion")
2. Digite um termo (opcional)
3. Clique em "Buscar"

### Busca Específica

- **Apenas Verbo Principal**: busca no verbo principal
- **Apenas Sinônimos**: busca apenas em sinônimos
- **Apenas Descrição**: busca nas definições (glosa)
- **Tudo**: busca em tudo (padrão)

### Expandir Exemplos

Clique em qualquer sinônimo para ver o exemplo de uso retirado de corpus

## 🔌 API REST

A aplicação fornece os seguintes endpoints:

### `GET /api/search`

Busca verbos com filtros

**Parâmetros:**

- `q`: Termo de busca (opcional se `tipo` for fornecido)
- `tipo`: Filtro por Tipo Semântico (opcional)
- `modo`: `tudo` | `chave` | `sinonimo` | `glosa` (padrão: `tudo`)
- `limite`: Máximo de resultados (padrão: 50)

**Exemplo:**

```bash
curl "http://localhost:5000/api/search?q=CORTAR&tipo=verb.change&modo=tudo&limite=10"
```

### `GET /api/categorias`

Lista todas as categorias semânticas

```bash
curl "http://localhost:5000/api/categorias"
```

### `GET /api/sugestoes`

Autocomplete de verbos

**Parâmetros:**

- `termo`: Termo para autocomplete
- `tipo`: `chave` | `sinonimo` (padrão: `chave`)
- `limite`: Máximo de sugestões (padrão: 10)

```bash
curl "http://localhost:5000/api/sugestoes?termo=COR&tipo=chave&limite=5"
```

### `GET /api/stats`

Estatísticas do banco de dados

```bash
curl "http://localhost:5000/api/stats"
```

## 📊 Estrutura de Dados

### Tabela `verbos`

```
id              INTEGER PRIMARY KEY
chave           TEXT UNIQUE         # Verbo principal (ex: CORTAR)
glosa           TEXT                # Descrição/definição
tipo_semantico  TEXT                # Categoria (ex: verb.change)
ili_code        TEXT                # Inter-Lingual Index code
synset_en       TEXT                # Sinônimos em inglês
exemplo_en      TEXT                # Exemplo em inglês
created_at      TIMESTAMP
```

### Tabela `sinonimos`

```
id              INTEGER PRIMARY KEY
verbo_id        INTEGER             # Foreign key para verbos.id
sinonimo        TEXT                # Palavra sinônima
exemplo_pt      TEXT                # Exemplo em português
```

## 🏗️ Deploy

### Render.com (Recomendado)

1. Faça push do projeto para GitHub
2. Crie conta em render.com
3. Conecte seu repositório
4. Configure:
   - Build Command: `pip install -r requirements.txt && python parser.py`
   - Start Command: `gunicorn app:app`
5. Deploy automático! 🚀

### Heroku

```bash
# Crie um Procfile
echo "web: gunicorn app:app" > Procfile

# Faça deploy
heroku login
heroku create seu-app-wordnet
git push heroku main
```

### Localhost (Desenvolvimento)

```bash
python app.py
```

## 🔧 Customização

### Mudar porta do servidor

Edite `app.py` no final:

```python
app.run(debug=True, host='0.0.0.0', port=8000)  # Muda para porta 8000
```

### Aumentar limite de resultados

Em `app.py`, mude o default em `search()`:

```python
limite = int(request.args.get('limite', 200))  # Aumenta para 200
```

### Modificar estilos

Edite `static/style.css` - todas as cores estão em `:root` no topo

## 📝 Formato de Dados Original

Cada arquivo .txt segue este padrão:

```
Chave: VERBO_PRINCIPAL
Glosa: Descrição do verbo
Tipo Semantico: verb.categoria
{
  sinonimo1: "exemplo em corpus"
  sinonimo2: "outro exemplo"
}
Alinhamento
  ILI: i123456
  Synset: english synset
  Glosa/Exemplo: Definição e exemplo em inglês
  Tipo Semantico: verb.categoria
```

## 🐛 Troubleshooting

### "Banco de dados não encontrado"

```bash
# Execute o parser primeiro
python parser.py
```

### Erro 500 na API

Verifique se o banco `wordnet.db` está no mesmo diretório de `app.py`

### Slow performance

- Aumente a memória disponível
- Use limite menor de resultados
- Considere usar PostgreSQL em produção

## 📚 Dados

- **Total de verbos**: 6.912
- **Total de sinônimos**: ~45.000
- **Categorias**: 15 tipos semânticos
- **Fonte**: WordNet Brasil + Princeton WordNet

## 📄 Licença

Este projeto usa dados do WordNet Brasil que segue licenças de código aberto.

## 👤 Autor

Desenvolvido como ferramenta de pesquisa em linguística computacional.

---

**Perguntas?** Verifique os comentários no código ou abra uma issue no GitHub!

🎉 **Aproveite a exploração!**
