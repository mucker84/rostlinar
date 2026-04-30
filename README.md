# 🌿 Rostlinář

Jednoduchá webová appka pro rozpoznávání rostlin pomocí GPT-4o-mini vision.

## Lokální spuštění

```bash
pip install -r requirements.txt
```

Do `.env` vlož svůj OpenAI klíč:
```
OPENAI_API_KEY=sk-...
```

Spuštění:
```bash
streamlit run app.py
```

## Nasazení na Streamlit Community Cloud

1. Nahraj projekt na GitHub (`.env` nepushuj! přidej do `.gitignore`)
2. Jdi na https://share.streamlit.io
3. Připoj GitHub repo, nastav `app.py` jako hlavní soubor
4. V sekci **Secrets** přidej:
   ```
   OPENAI_API_KEY = "sk-..."
   ```
5. Klikni Deploy — hotovo!

## Spotřeba tokenů

Používá `gpt-4o-mini` s `detail: low` — přibližně **~500-800 tokenů na dotaz**, 
což je cca $0.0003 za rozpoznání. Velmi levné.
