# 📚 Guia Passo-a-Passo: Subir para GitHub

## 1️⃣ Criar Repositório no GitHub

1. Acesse [github.com/new](https://github.com/new)
2. Preencha:
   - **Repository name:** `wordnet-br-app`
   - **Description:** WordNet Brasil - Busca Semântica de Verbos Portugueses
   - **Visibility:** Public (recomendado)
3. **NÃO** marque "Add README.md" (já temos)
4. Clique em **"Create repository"**

Você receberá instruções assim:

```bash
git remote add origin https://github.com/SEU_USER/wordnet-br-app.git
git branch -M main
git push -u origin main
```

---

## 2️⃣ Fazer Upload dos Arquivos

```bash
# Abra o terminal neste diretório
cd /Users/bentosilva/Dropbox/0__DeepLearning/wordnet_br/wordnet_app

# Inicialize Git
git init

# Adicione todos os arquivos
git add .

# Faça commit
git commit -m "Initial commit: WordNet BR web app"

# Copie o comando que GitHub forneceu e execute:
# (substitua SEU_USER pelo seu usuário do GitHub)
git remote add origin https://github.com/SEU_USER/wordnet-br-app.git
git branch -M main
git push -u origin main
```

---

## 3️⃣ Fazer Deploy em Render.com (GRÁTIS!)

### A. Crie conta em Render.com

1. Vá para [render.com](https://render.com)
2. Clique em **"Sign up with GitHub"**
3. Conecte sua conta GitHub
4. Clique em **"Authorize render-oss"**

### B. Deploy a aplicação

1. No dashboard do Render, clique em **"New +"**
2. Selecione **"Web Service"**
3. Conecte ao seu repositório `wordnet-br-app`
4. Configure:
   - **Name:** `wordnet-br-app` (ou outro nome)
   - **Environment:** `Python 3`
   - **Build Command:**
     ```
     pip install -r requirements.txt && python parser.py
     ```
   - **Start Command:**
     ```
     gunicorn app:app
     ```
   - **Instance Type:** Free (ou pago se quiser performance)

5. Clique em **"Create Web Service"**

⏳ Espere ~5 minutos e pronto! Seu app estará online! 🎉

---

## 4️⃣ Alternativa: Deploy em Heroku

Se preferir Heroku:

```bash
# 1. Instale Heroku CLI em seu Mac
brew tap heroku/brew && brew install heroku

# 2. Faça login
heroku login

# 3. Crie aplicação
heroku create seu-app-wordnet-br

# 4. Faça push
git push heroku main

# 5. Abra a aplicação
heroku open
```

---

## 5️⃣ Verificar se está funcionando

Após fazer deploy:

- **Render:** `https://wordnet-br-app.onrender.com`
- **Heroku:** `https://seu-app-wordnet-br.herokuapp.com`

Teste buscando por "CORTAR" no campo de busca!

---

## 📝 IMPORTANTE: Variáveis de Ambiente

**Em desenvolvimento local:** Funciona normalmente

**Em produção (Render/Heroku):** Se mudar a porta, adicione:

```bash
export PORT=5000
```

Mas a aplicação já está configurada para usar automaticamente a porta fornecida pelo servidor.

---

## 🐛 Troubleshooting

### Erro: "Banco de dados não encontrado"

- O `parser.py` deve rodar no **Build Command**
- Render executa isso automaticamente antes de iniciar

### Erro: "ModuleNotFoundError: No module named 'flask'"

- Certifique-se que `requirements.txt` está atualizado
- Execute: `pip install -r requirements.txt`

### Performance lenta em produção

- Use a tier paga do Render para melhor performance
- Considere PostgreSQL em vez de SQLite para múltiplos usuários

---

## 📊 Resultados Esperados

Depois de fazer deploy:

✅ Aplicação online 24/7  
✅ Todos podem acessar via link  
✅ Banco de dados com 2.852 verbos + 22.231 sinônimos  
✅ Busca rápida com índices SQLite  
✅ Interface responsiva em mobile  
✅ Alinhamento Princeton WordNet funcionando

---

## 🎯 Próximos Passos (Opcional)

- [ ] Melhorar design com Tailwind CSS
- [ ] Adicionar filtros avançados
- [ ] Implementar login de usuários
- [ ] Adicionar export CSV/JSON
- [ ] Criar API pública documentada (Swagger)
- [ ] Migrar para PostgreSQL em produção
- [ ] Adicionar testes automatizados
- [ ] Configurar CI/CD com GitHub Actions

---

**Precisa de ajuda?** Consulte:

- [Render.com Docs](https://render.com/docs)
- [Heroku Docs](https://devcenter.heroku.com)
- [Flask Deployment](https://flask.palletsprojects.com/en/latest/deploying/)

🚀 **Boa sorte no deploy!**
