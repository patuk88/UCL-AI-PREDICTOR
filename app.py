import streamlit as st
import pandas as pd
import joblib
import numpy as np
import plotly.graph_objects as go
import time
import base64
import os
from itertools import combinations

# --- 1. KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="UEFA Champions League",
    page_icon="🏆",
    layout="wide"
)

# --- 2. FUNGSI BASE64 UNTUK LOGO LOKAL ---
def get_base64_of_bin_file(bin_file):
    if os.path.exists(bin_file):
        with open(bin_file, 'rb') as f:
            data = f.read()
        return base64.b64encode(data).decode()
    return None

barca_b64 = get_base64_of_bin_file('barca.png')
juve_b64 = get_base64_of_bin_file('juve.png')
atletico_b64 = get_base64_of_bin_file('atletico.png')

# --- DATABASE LOGO ---
TEAM_LOGOS = {
    'Real Madrid': 'https://upload.wikimedia.org/wikipedia/en/thumb/5/56/Real_Madrid_CF.svg/1200px-Real_Madrid_CF.svg.png',
    'Man City': 'https://upload.wikimedia.org/wikipedia/en/thumb/e/eb/Manchester_City_FC_badge.svg/1200px-Manchester_City_FC_badge.svg.png',
    'Liverpool': 'https://upload.wikimedia.org/wikipedia/en/thumb/0/0c/Liverpool_FC.svg/1200px-Liverpool_FC.svg.png',
    'Barcelona': f"data:image/png;base64,{barca_b64}" if barca_b64 else "https://www.logo.wine/a/logo/FC_Barcelona/FC_Barcelona-Logo.wine.svg",
    'Juventus': f"data:image/png;base64,{juve_b64}" if juve_b64 else "https://www.logo.wine/a/logo/Juventus_F.C./Juventus_F.C.-Logo.wine.svg",
    'Atletico Madrid': f"data:image/png;base64,{atletico_b64}" if atletico_b64 else "https://upload.wikimedia.org/wikipedia/en/thumb/f/f4/Atletico_Madrid_2017_logo.svg/1200px-Atletico_Madrid_2017_logo.svg.png",
    'Arsenal': 'https://upload.wikimedia.org/wikipedia/en/thumb/5/53/Arsenal_FC.svg/1200px-Arsenal_FC.svg.png',
    'Inter Milan': 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/FC_Internazionale_Milano_2021.svg/1024px-FC_Internazionale_Milano_2021.svg.png',
    'Bayern Munich': 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1b/FC_Bayern_M%C3%BCnchen_logo_%282017%29.svg/1200px-FC_Bayern_M%C3%BCnchen_logo_%282017%29.svg.png',
    'PSG': 'https://upload.wikimedia.org/wikipedia/en/thumb/a/a7/Paris_Saint-Germain_F.C..svg/1200px-Paris_Saint-Germain_F.C..svg.png',
    'Bayer Leverkusen': 'https://upload.wikimedia.org/wikipedia/en/thumb/5/59/Bayer_04_Leverkusen_logo.svg/1200px-Bayer_04_Leverkusen_logo.svg.png',
    'AC Milan': 'https://upload.wikimedia.org/wikipedia/commons/thumb/d/d0/Logo_of_AC_Milan.svg/1200px-Logo_of_AC_Milan.svg.png',
    'Dortmund': 'https://upload.wikimedia.org/wikipedia/commons/thumb/6/67/Borussia_Dortmund_logo.svg/1200px-Borussia_Dortmund_logo.svg.png'
}

# --- DATABASE INFO PEMAIN & FORM ---
TEAM_INFO = {
    'Real Madrid': {'stars': ['Mbappe', 'Vinicius', 'Bellingham'], 'form': ['W', 'W', 'D', 'W', 'L']},
    'Man City': {'stars': ['Haaland', 'De Bruyne', 'Foden'], 'form': ['W', 'W', 'W', 'D', 'W']},
    'Barcelona': {'stars': ['Yamal', 'Lewandowski', 'Raphinha'], 'form': ['W', 'L', 'W', 'W', 'W']},
    'Liverpool': {'stars': ['Salah', 'Diaz', 'Mac Allister'], 'form': ['W', 'W', 'W', 'W', 'D']},
    'Bayern Munich': {'stars': ['Kane', 'Musiala', 'Sane'], 'form': ['W', 'D', 'L', 'W', 'W']},
    'Arsenal': {'stars': ['Saka', 'Odegaard', 'Rice'], 'form': ['D', 'W', 'L', 'W', 'W']},
    'Inter Milan': {'stars': ['Lautaro', 'Barella', 'Thuram'], 'form': ['W', 'W', 'D', 'W', 'W']},
    'Juventus': {'stars': ['Vlahovic', 'Yildiz', 'Koopmeiners'], 'form': ['D', 'D', 'W', 'D', 'W']},
    'AC Milan': {'stars': ['Leao', 'Pulisic', 'Morata'], 'form': ['L', 'W', 'W', 'L', 'D']},
    'PSG': {'stars': ['Dembele', 'Barcola', 'Hakimi'], 'form': ['W', 'D', 'W', 'W', 'L']},
    'Dortmund': {'stars': ['Guirassy', 'Brandt', 'Sabitzer'], 'form': ['L', 'W', 'L', 'W', 'W']},
    'Bayer Leverkusen': {'stars': ['Wirtz', 'Boniface', 'Xhaka'], 'form': ['D', 'W', 'D', 'W', 'W']},
    'Atletico Madrid': {'stars': ['Griezmann', 'Alvarez', 'De Paul'], 'form': ['W', 'D', 'L', 'D', 'W']}
}

# --- 3. CSS CUSTOM ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syncopate:wght@400;700&family=Inter:wght@300;400;600&display=swap');
    .stApp { background: radial-gradient(circle, #00122e, #000814); color: white; font-family: 'Inter', sans-serif; }
    h1, h2, h3 { font-family: 'Syncopate', sans-serif !important; color: #ffd700; text-transform: uppercase; letter-spacing: 2px; }
    .logo-glow { filter: brightness(1.5) drop-shadow(0px 0px 15px rgba(255, 255, 255, 0.6)); margin-bottom: 20px; }
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 215, 0, 0.1);
        border-radius: 15px; padding: 15px; transition: 0.3s ease;
    }
    .stButton>button {
        background: linear-gradient(90deg, #ffd700 0%, #b8860b 100%);
        border: none; color: black; font-weight: bold; border-radius: 8px; font-size: 0.7rem; width: 100%;
    }
    .stExpander { background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 215, 0, 0.1); border-radius: 10px; margin-top: -10px; margin-bottom: 20px;}
    </style>
    """, unsafe_allow_html=True)

# --- 4. LOAD ASSETS ---
@st.cache_resource
def load_assets():
    try:
        model = joblib.load('models/ucl_model.pkl')
        encoder = joblib.load('models/ucl_encoder.pkl')
        df = pd.read_csv('data/processed/ucl_cleaned.csv')
        return model, encoder, df
    except: return None, None, None

model, encoder, df = load_assets()

if 'h_team' not in st.session_state: st.session_state.h_team = None
if 'a_team' not in st.session_state: st.session_state.a_team = None

# --- 5. SIDEBAR ---
with st.sidebar:
    st.markdown('<div style="text-align:center;"><img src="https://upload.wikimedia.org/wikipedia/id/thumb/b/bf/UEFA_Champions_League_logo_2.svg/1200px-UEFA_Champions_League_logo_2.svg.png" class="logo-glow" width="100"></div>', unsafe_allow_html=True)
    menu = st.radio("MENU UTAMA", ["📊 DASHBOARD", "📅 SEMUA JADWAL", "🔮 PREDIKTOR"])

if model is not None:
    teams = sorted(list(encoder.classes_))

    if menu == "📊 DASHBOARD":
        st.title("🏆 LEAGUE STATS")
        c1, c2, c3 = st.columns(3)
        c1.markdown(f"<div class='glass-card'><h3>{len(df)}</h3><p>Total Data</p></div>", unsafe_allow_html=True)
        c2.markdown(f"<div class='glass-card'><h3>{len(teams)}</h3><p>Tim Elit</p></div>", unsafe_allow_html=True)
        c3.markdown(f"<div class='glass-card'><h3>2025</h3><p>Season</p></div>", unsafe_allow_html=True)
        st.bar_chart(df.groupby('HomeTeam')['HS'].mean())

    elif menu == "📅 SEMUA JADWAL":
        st.title("📅 UEFA Champions League")
        all_matches = list(combinations(teams, 2))
        col_left, col_right = st.columns(2)
        
        for i, (h, a) in enumerate(all_matches):
            target_col = col_left if i % 2 == 0 else col_right
            with target_col:
                # CARD TAMPILAN
                st.markdown(f"""
                <div class="glass-card" style="border-bottom:none; border-radius:15px 15px 0 0;">
                    <div style="display: flex; align-items: center; justify-content: space-between; text-align: center;">
                        <div style="flex: 1;"><img src="{TEAM_LOGOS.get(h)}" width="40"><p style="font-size:0.7rem; font-weight:bold; margin:0;">{h}</p></div>
                        <div style="flex: 0.4;"><p style="color:#ffd700; font-weight:bold; margin:0;">VS</p></div>
                        <div style="flex: 1;"><img src="{TEAM_LOGOS.get(a)}" width="40"><p style="font-size:0.7rem; font-weight:bold; margin:0;">{a}</p></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # FITUR BARU: EXPANDER DETAIL
                with st.expander("🔍 DETAIL TIM & FORM"):
                    c1, c2 = st.columns(2)
                    for team, col in [(h, c1), (a, c2)]:
                        info = TEAM_INFO.get(team, {'stars': ['N/A'], 'form': ['-']})
                        with col:
                            st.markdown(f"**⭐ Stars:**")
                            st.caption(", ".join(info['stars']))
                            form_html = "".join([f'<span style="background:{"#28a745" if r=="W" else "#dc3545" if r=="L" else "#6c757d"}; padding:2px 5px; border-radius:3px; margin-right:2px; font-size:9px;">{r}</span>' for r in info['form']])
                            st.markdown(f"**Form:** {form_html}", unsafe_allow_html=True)

                if st.button(f"PREDIKSI ANALISIS #{i+1}", key=f"btn_{h}_{a}"):
                    st.session_state.h_team, st.session_state.a_team = h, a
                    st.toast(f"{h} vs {a} terpilih!")

    elif menu == "🔮 PREDIKTOR":
        st.title("🔮 AI ENGINE")
        h_sel = st.selectbox("TIM KANDANG", teams, index=teams.index(st.session_state.h_team) if st.session_state.h_team in teams else 0)
        a_sel = st.selectbox("TIM TAMU", teams, index=teams.index(st.session_state.a_team) if st.session_state.a_team in teams else 1)

        if st.button("🔍PREDIKSI SEKARANG"):
            input_data = np.array([[encoder.transform([h_sel])[0], encoder.transform([a_sel])[0]]])
            prob = model.predict_proba(input_data)[0]
            winner = [a_sel, "DRAW", h_sel][np.argmax(prob)]
            
            st.divider()
            r1, r2 = st.columns([1, 1.5])
            with r1:
                st.markdown(f"""<div class="glass-card" style="text-align:center;"><img src="{TEAM_LOGOS.get(winner)}" width="80"><h2 style="color:#ffd700;">{winner}</h2><p>Confidence: {prob[np.argmax(prob)]*100:.1f}%</p></div>""", unsafe_allow_html=True)
            with r2:
                fig = go.Figure(go.Pie(labels=[h_sel, "Draw", a_sel], values=[prob[2], prob[1], prob[0]], hole=.6, marker=dict(colors=['#ffd700', '#333', '#0044ff'])))
                fig.update_layout(margin=dict(t=0,b=0,l=0,r=0), paper_bgcolor='rgba(0,0,0,0)', font_color='white', height=250)
                st.plotly_chart(fig, use_container_width=True)
else:
    st.error("Model tidak ditemukan!")