import streamlit as st
from openai import OpenAI
import base64
import os
from dotenv import load_dotenv

load_dotenv()

# --- Page config ---
st.set_page_config(
    page_title="🌿 Rostlinář",
    page_icon="🌿",
    layout="centered",
)

# --- Custom CSS ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=DM+Sans:wght@300;400;500&display=swap');

/* Celková stránka */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Pozadí */
.stApp {
    background: linear-gradient(160deg, #0f1f0f 0%, #1a2f1a 50%, #0d1a10 100%);
    min-height: 100vh;
}

/* Nadpis */
h1 {
    font-family: 'Playfair Display', serif !important;
    font-size: 2.4rem !important;
    color: #a8d5a2 !important;
    text-align: center;
    letter-spacing: -0.5px;
    margin-bottom: 0 !important;
}

.subtitle {
    text-align: center;
    color: #5a8a5a;
    font-size: 0.9rem;
    font-weight: 300;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 2rem;
}

/* Upload area */
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.04) !important;
    border: 1.5px dashed #3a6b3a !important;
    border-radius: 16px !important;
    padding: 1rem !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: #6aaa6a !important;
    background: rgba(106,170,106,0.06) !important;
}

/* Tlačítko */
.stButton > button {
    background: linear-gradient(135deg, #2d5a2d, #4a8a4a) !important;
    color: #d4f0d4 !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.7rem 2rem !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.05em !important;
    width: 100% !important;
    transition: all 0.2s ease !important;
    cursor: pointer !important;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #3a7a3a, #5a9a5a) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(74,138,74,0.3) !important;
}

/* Výsledková karta */
.result-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(168,213,162,0.2);
    border-radius: 20px;
    padding: 1.8rem;
    margin-top: 1.5rem;
    backdrop-filter: blur(10px);
}

.plant-name {
    font-family: 'Playfair Display', serif;
    font-size: 1.8rem;
    color: #a8d5a2;
    margin: 0 0 0.2rem 0;
}

.plant-latin {
    font-style: italic;
    color: #5a8a5a;
    font-size: 0.95rem;
    margin: 0 0 1.2rem 0;
}

.plant-desc {
    color: #c8e8c4;
    font-size: 0.95rem;
    line-height: 1.7;
    margin-bottom: 1rem;
}

.plant-tip {
    background: rgba(168,213,162,0.08);
    border-left: 3px solid #4a8a4a;
    border-radius: 0 10px 10px 0;
    padding: 0.8rem 1rem;
    color: #a8d5a2;
    font-size: 0.9rem;
    line-height: 1.6;
}

.tip-label {
    font-weight: 500;
    color: #6aaa6a;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.3rem;
}

/* Obrázek */
[data-testid="stImage"] img {
    border-radius: 16px !important;
    max-height: 340px !important;
    object-fit: cover !important;
    width: 100% !important;
}

/* Skrýt zbytečné Streamlit prvky */
#MainMenu, footer, header {visibility: hidden;}
.block-container {
    padding-top: 3rem !important;
    padding-bottom: 3rem !important;
    max-width: 480px !important;
}
</style>
""", unsafe_allow_html=True)


# --- Header ---
st.markdown("<h1>🌿 Rostlinář</h1>", unsafe_allow_html=True)
st.markdown('<p class="subtitle">Rozpoznání rostlin pomocí AI</p>', unsafe_allow_html=True)


# --- OpenAI client ---
@st.cache_resource
def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("❌ Chybí OPENAI_API_KEY v .env souboru")
        st.stop()
    return OpenAI(api_key=api_key)


def identify_plant(image_bytes: bytes) -> dict:
    client = get_client()
    b64 = base64.b64encode(image_bytes).decode("utf-8")

    prompt = """Jsi botanický expert. Podívej se na fotku a identifikuj rostlinu/keř/strom.
Odpověz POUZE v tomto formátu (bez dalšího textu):

NÁZEV: [český název]
LATINSKY: [latinský název]
POPIS: [2-3 věty o rostlině]
TIP: [1 praktická zajímavost – zalévání, jedovatost, využití, nebo zajímavost]

Pokud rostlinu nepoznáš, napiš u názvu "Neznámá rostlina" a u ostatních polí svůj nejlepší odhad."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=300,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{b64}",
                            "detail": "low"  # šetří tokeny
                        }
                    },
                    {"type": "text", "text": prompt}
                ]
            }
        ]
    )

    text = response.choices[0].message.content.strip()

    # Parsování odpovědi
    result = {"název": "", "latinsky": "", "popis": "", "tip": ""}
    for line in text.split("\n"):
        if line.startswith("NÁZEV:"):
            result["název"] = line.replace("NÁZEV:", "").strip()
        elif line.startswith("LATINSKY:"):
            result["latinsky"] = line.replace("LATINSKY:", "").strip()
        elif line.startswith("POPIS:"):
            result["popis"] = line.replace("POPIS:", "").strip()
        elif line.startswith("TIP:"):
            result["tip"] = line.replace("TIP:", "").strip()

    return result


# --- Upload ---
uploaded = st.file_uploader(
    "Nahraj fotku rostliny",
    type=["jpg", "jpeg", "png", "webp"],
    label_visibility="collapsed"
)

if uploaded:
    st.image(uploaded, use_container_width=True)
    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("🔍 Zjistit co to je"):
        with st.spinner("Analyzuji rostlinu..."):
            try:
                result = identify_plant(uploaded.read())

                if result["název"]:
                    st.markdown(f"""
                    <div class="result-card">
                        <p class="plant-name">{result['název']}</p>
                        <p class="plant-latin">{result['latinsky']}</p>
                        <p class="plant-desc">{result['popis']}</p>
                        <div class="plant-tip">
                            <div class="tip-label">💡 Tip</div>
                            {result['tip']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.error("Nepodařilo se zpracovat odpověď. Zkus to znovu.")

            except Exception as e:
                st.error(f"Chyba: {str(e)}")
else:
    st.markdown(
        "<p style='text-align:center; color:#3a6b3a; font-size:0.85rem; margin-top:1rem;'>"
        "Podporované formáty: JPG, PNG, WEBP</p>",
        unsafe_allow_html=True
    )
