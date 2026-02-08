import streamlit as st
import requests
import json
import os
from datetime import datetime

# --- CONFIGURACIÓN Y ESTILOS ---
st.set_page_config(
    page_title="Brasil God | Conversor Premium",
    page_icon="🇧🇷",
    layout="centered"
)

def local_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .main {
        background-color: #f8fafc;
    }
    
    /* Header Estilo God */
    .header-container {
        background: linear-gradient(135deg, #064e3b 0%, #065f46 50%, #064e3b 100%);
        padding: 2.5rem 1.5rem;
        border-radius: 0 0 40px 40px;
        margin: -6rem -2rem 2rem -2rem;
        text-align: center;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
    }
    
    .logo-text {
        color: white;
        font-weight: 900;
        font-size: 1.8rem;
        line-height: 1;
        letter-spacing: -0.05em;
        font-style: italic;
    }
    
    .badge-god {
        background: linear-gradient(135deg, #f59e0b, #d97706);
        color: #064e3b;
        padding: 0.2rem 0.8rem;
        border-radius: 12px;
        font-weight: 900;
        font-size: 1.2rem;
        display: inline-block;
        margin-left: 5px;
        transform: rotate(-2deg);
        border: 2px solid rgba(255,255,255,0.2);
    }
    
    /* Cards de Resultados */
    .result-card {
        background: white;
        padding: 1.5rem;
        border-radius: 28px;
        border: 1px solid #f1f5f9;
        box-shadow: 0 4px 15px rgba(0,0,0,0.03);
        margin-bottom: 1rem;
        position: relative;
        overflow: hidden;
    }
    
    .result-card-dark {
        background: #0f172a;
        color: white;
        padding: 1.5rem;
        border-radius: 28px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    
    .currency-label {
        font-size: 0.7rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.15em;
        color: #10b981;
    }
    
    .currency-value {
        font-size: 2.5rem;
        font-weight: 900;
        letter-spacing: -0.05em;
        margin: 0.5rem 0;
    }
    
    .rate-badge {
        font-size: 0.7rem;
        background: #f1f5f9;
        color: #64748b;
        padding: 0.3rem 0.6rem;
        border-radius: 10px;
        font-weight: 700;
    }
    
    .rate-badge-dark {
        font-size: 0.7rem;
        background: rgba(255,255,255,0.05);
        color: #94a3b8;
        padding: 0.3rem 0.6rem;
        border-radius: 10px;
        font-weight: 700;
    }

    /* Ocultar elementos de Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

# --- LÓGICA DE DATOS ---
CACHE_FILE = "rates_cache.json"

def get_rates(base="BRL"):
    try:
        url = f"https://open.er-api.com/v6/latest/{base}"
        res = requests.get(url, timeout=5)
        data = res.json()
        if data["result"] == "success":
            data['fetched_at'] = datetime.now().strftime("%d/%m/%Y %H:%M")
            # Guardar en cache
            cache = {}
            if os.path.exists(CACHE_FILE):
                with open(CACHE_FILE, "r") as f: cache = json.load(f)
            cache[base] = data
            with open(CACHE_FILE, "w") as f: json.dump(cache, f)
            return data, "api"
    except:
        pass
    
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            cache = json.load(f)
            if base in cache: return cache[base], "cache"
    
    return None, "error"

# --- RENDERIZADO ---
local_css()

# Header Custom
st.markdown("""
<div class="header-container">
    <div class="logo-text">BRASIL CONVERTER <span class="badge-god">GOD</span></div>
    <div style="color: #a7f3d0; font-size: 0.7rem; font-weight: 700; margin-top: 10px; letter-spacing: 0.2em; text-transform: uppercase;">
        La guía posta para el Real
    </div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["💰 CAMBIO", "🛍️ PRECIOS", "🧭 GUÍA"])

with tab1:
    col_a, col_b = st.columns([1, 1])
    with col_a:
        base_curr = st.selectbox("Tengo en mano", ["BRL", "USD", "ARS", "EUR", "CLP", "UYU", "MXN"], index=0)
    with col_b:
        markup = st.slider("Comisión %", 0, 75, 0, help="Sumá el 60% si pagás con tarjeta argentina")

    monto = st.number_input(f"Monto en {base_curr}", min_value=0.0, step=10.0, format="%.2f")

    data, source = get_rates(base_curr)

    if data:
        st.markdown(f"<p style='text-align: center; font-size: 0.6rem; color: #94a3b8; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 20px;'>Actualizado: {data['fetched_at']} ({source})</p>", unsafe_allow_html=True)
        
        # Monedas a mostrar
        targets = ["ARS", "BRL", "USD", "EUR"]
        if base_curr in targets: targets.remove(base_curr)

        for target in targets:
            rate = data['rates'].get(target, 0) * (1 + markup/100)
            resultado = monto * rate
            
            is_ars = target == "ARS"
            card_class = "result-card-dark" if is_ars else "result-card"
            badge_class = "rate-badge-dark" if is_ars else "rate-badge"
            
            label_map = {"ARS": "Pesos Argentinos", "BRL": "Reais (Brasil)", "USD": "Dólares (EE.UU)", "EUR": "Euros"}
            
            st.markdown(f"""
            <div class="{card_class}">
                <div class="currency-label">{label_map.get(target, target)}</div>
                <div class="currency-value">{target} {resultado:,.2f}</div>
                <div class="{badge_class}">1 {base_curr} = {rate:,.4f} {target}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.error("No se pudieron cargar las tasas. Conéctate a internet.")

with tab2:
    st.markdown("<h3 style='font-weight: 900; letter-spacing: -0.05em;'>GUÍA DE COMPRAS</h3>", unsafe_allow_html=True)
    
    # Items de tecnología referenciales
    tech_items = [
        {"name": "iPhone 15 128GB", "brl": 4800, "cat": "Apple"},
        {"name": "AirPods Pro 2", "brl": 1800, "cat": "Audio"},
        {"name": "PlayStation 5 Slim", "brl": 3500, "cat": "Gaming"},
        {"name": "JBL Flip 6", "brl": 550, "cat": "Audio"},
        {"name": "Samsung S24 Ultra", "brl": 7200, "cat": "Mobile"}
    ]
    
    # Necesitamos tasas de BRL para la guía
    brl_data, _ = get_rates("BRL")
    
    for item in tech_items:
        ars_price = "N/A"
        usd_price = "N/A"
        if brl_data:
            ars_price = f"$ {item['brl'] * brl_data['rates'].get('ARS', 0):,.0f}"
            usd_price = f"u$d {item['brl'] * brl_data['rates'].get('USD', 0):,.0f}"
            
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 20px; border: 1px solid #f1f5f9; margin-bottom: 0.8rem; display: flex; justify-content: space-between; align-items: center;">
            <div>
                <div style="font-size: 0.6rem; font-weight: 800; color: #94a3b8; text-transform: uppercase;">{item['cat']}</div>
                <div style="font-weight: 800; color: #1e293b;">{item['name']}</div>
            </div>
            <div style="text-align: right;">
                <div style="font-weight: 900; color: #10b981;">R$ {item['brl']}</div>
                <div style="font-size: 0.7rem; font-weight: 700; color: #64748b;">{ars_price} | {usd_price}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

with tab3:
    tips = [
        {"t": "Dinheiro Vivo", "d": "En quioscos de playa, el efectivo es rey. Tené siempre unos 100 Reales para emergencias."},
        {"t": "Economía PIX", "d": "Es el pago estrella. Preguntá siempre por el 'Desconto no PIX' (5-15% menos)."},
        {"t": "Seguridad", "d": "El celular se usa adentro de los locales. En la calle, perfil bajo y disfrutá el paisaje."}
    ]
    
    for tip in tips:
        st.info(f"**{tip['t']}**: {tip['d']}")

st.markdown("---")
st.caption("Brasil God App - Edición Streamlit")
