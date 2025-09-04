# Painel de Confecção — Streamlit Dashboard

Dashboard interativo feito em **Streamlit** para acompanhamento de indicadores da confecção (produção, pedidos, etc.).  
Este repositório contém o código-fonte do app e instruções para rodar localmente ou implantar via **Streamlit Community Cloud**.

## 🚀 Como rodar localmente

```bash
# 1) (opcional) criar e ativar um virtualenv
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux/macOS
# source .venv/bin/activate

# 2) instalar dependências
pip install -r requirements.txt

# 3) rodar o app
streamlit run app.py
```

> Dica: se aparecer aviso sobre `use_container_width`, troque por `width="stretch"` ou `width="content"`.

## 📦 Estrutura (resumo)

```
painel-confeccao-streamlit/
├─ app.py
├─ requirements.txt
├─ .gitignore
└─ README.md
```

## 🔐 Variáveis de ambiente / credenciais
Se o app usa credenciais (banco de dados, APIs), crie um arquivo `.env` localmente ou use o `secrets.toml` do Streamlit Cloud. **Nunca** faça commit de senhas.  
- Local: `.env` (carregue com `python-dotenv`)  
- Streamlit Cloud: crie `Secrets` no painel do app.

## ☁️ Implantação (Streamlit Community Cloud)
1. Faça **fork** ou crie um **novo repositório** no GitHub com estes arquivos.
2. Vá em **https://share.streamlit.io** e conecte sua conta do GitHub.
3. Selecione o repositório e configure:
   - **Main file path**: `app.py`
   - **Python version**: 3.10+
   - **Packages**: via `requirements.txt`
   - **Secrets**: (se precisar) configure no menu **Settings → Secrets**.

## 🧪 Boas práticas
- Use `st.cache_data`/`st.cache_resource` para dados pesados.
- Separe credenciais com `.env`/`secrets.toml`.
- Adicione prints/imagens do dashboard neste README (pasta `assets/`).

---

Feito com ❤️ em Streamlit.
