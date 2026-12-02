import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go 
import urllib.parse 
import datetime
import calendar
from fpdf import FPDF
import base64
import re

# ==========================================
# ⚙️ KONFIGURASI HALAMAN
# ==========================================
try:
    st.set_page_config(page_title="Executive Dashboard - Swasa Edition", layout="wide", page_icon="logo_laporan_bulanan.png")
except:
    st.set_page_config(page_title="Executive Dashboard - Swasa Edition", layout="wide", page_icon="✨")

# ==========================================
# 🚫 SEMBUNYIKAN ELEMEN STREAMLIT 
# ==========================================
hide_streamlit_style = """
            <style>
            #MainMenu {visibility: hidden !important;}
            footer {visibility: hidden !important;}
            header {visibility: hidden !important;}
            [data-testid="stHeader"] {visibility: hidden !important;}
            [data-testid="stToolbar"] {visibility: hidden !important;}
            [data-testid="stDecoration"] {visibility: hidden !important;}
            .stDeployButton {display: none !important;}
            .reportview-container .main .block-container {padding-top: 1rem;}
            </style>
            """
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

# ==========================================
# 🔒 SISTEM KEAMANAN (LOGIN USER & PASS)
# ==========================================
USER_RAHASIA = "mahesya13"
PASS_RAHASIA = "swasa226"

def check_login():
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    if not st.session_state["logged_in"]:
        st.markdown("""<style>.login-box {max-width: 400px; margin: 100px auto; padding: 30px; border-radius: 15px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); background-color: white; text-align: center;}</style>""", unsafe_allow_html=True)
        c1, c2, c3 = st.columns([1,2,1])
        with c2:
            st.markdown("### 🔒 ACCESS RESTRICTED")
            st.info("Silakan Login untuk mengakses Dashboard Pabrik.")
            user_input = st.text_input("Username:", key="user_input")
            pass_input = st.text_input("Password:", type="password", key="pass_input")
            if st.button("LOGIN", type="primary"):
                if user_input == USER_RAHASIA and pass_input == PASS_RAHASIA:
                    st.session_state["logged_in"] = True
                    st.rerun()
                else:
                    st.error("❌ Username atau Password Salah!")
        return False
    else:
        return True

if not check_login():
    st.stop()

# ==========================================
# 🚀 MULAI KONTEN DASHBOARD
# ==========================================
st.markdown("""
<style>
    .header-container { padding-top: 10px; padding-bottom: 20px; }
    .main-header { font-size: 42px; font-weight: 900; background: linear-gradient(90deg, #005bea 0%, #00c6fb 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-align: left; margin-bottom: 5px; line-height: 1.1; filter: drop-shadow(0px 0px 3px rgba(0, 198, 251, 0.3)); }
    .sub-header { font-size: 18px; color: #546e7a; text-align: left; margin-bottom: 15px; font-weight: 500; }
    .dev-credit { font-size: 15px; color: #b0bec5; font-weight: 500; font-style: italic; text-align: left; margin-top: 10px; letter-spacing: 0.5px; }
    .kpi-card { background: white; border-radius: 15px; padding: 20px; text-align: center; box-shadow: 0 4px 15px rgba(0,0,0,0.08); border-left: 5px solid #3498db; margin-bottom: 10px; transition: transform 0.3s, box-shadow 0.3s; }
    .kpi-card:hover { transform: translateY(-5px); box-shadow: 0 8px 25px rgba(0,0,0,0.15); }
    .kpi-title { font-size: 13px; color: #95a5a6; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; }
    .kpi-value { font-size: 26px; font-weight: 800; color: #2c3e50; margin-top: 8px; }
    .kpi-unit { font-size: 12px; color: #bdc3c7; font-weight: 500;}
    .border-prod { border-left-color: #005bea !important; }
    .border-qual { border-left-color: #00c6fb !important; }
    .border-chem { border-left-color: #ff9a44 !important; }
    .border-phys { border-left-color: #a18cd1 !important; }
    .empty-state { text-align: center; padding: 40px; background-color: #f8f9fa; border: 2px dashed #d1d8e0; border-radius: 15px; color: #7f8c8d; }
    .forecast-box { padding: 20px; border-radius: 15px; color: white; margin-bottom: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 1. SIDEBAR 
# ==========================================
with st.sidebar:
    st.title("🎛️ Control Panel")
    st.divider()
    st.header("📅 Pilih Data Bulan")

    DATABASE_ID = {
        "JANUARY": "1yccpRefabM87-Ltzg0lbMHcsR2Qs6ZxPGd5A15jAHZ4", 
        "FEBRUARY": "1MHNmJpBXMHdgHdP85Wogm4olK1dgiIFTySpEzTrqzEg", 
        "MARCH": "1MXJPZFhB423ZpfdE6hJ6C9SlfqAF1zFmtqx6mLmT3sg",    
        "APRIL": "1JbBqhS0GIdctKL0g9Dvx4n6S3P6O3uQyXpkgjqaFK_k",    
        "MAY": "18clTxPDDLXZNvk1MndzpqPADtDgSfdFM1YnwpVOpU7Y", 
        "JUNE": "1iO1l1xSmVV17HKT9xnmC_71zmjblLqnM9_8SmXp8M2s",
        "JULY": "1-92KA_tFnsOt_MBrZf0xEXmqtWW0fVB-9MPooppR1EA", 
        "AUGUST": "1Rfjz1JeZG47OtcDr-lQYZqGuzvn2l4OgwqgmS4TG0kA",
        "SEPTEMBER": "17_pezGi3WJQwTSj_vmzs09RzZZR8oF8O1djGLdFx5DQ",
        "OCTOBER": "1qKmzahwZaeLq5m9mW0eZxea0MuBNFZ5efkj-2jzdCl4",
        "NOVEMBER": "1vNjoBpkxbGEQC1Uj9XAa8qjcrs0ZeFi7rJUbPJRlnHE", 
        "DECEMBER": "1WvkPsEo22qIJisAs1AOKqQLqovuTr2zbVwfxkGhUGmI",
    }

    bulan_map = { "JANUARY": 1, "FEBRUARY": 2, "MARCH": 3, "APRIL": 4, "MAY": 5, "JUNE": 6, "JULY": 7, "AUGUST": 8, "SEPTEMBER": 9, "OCTOBER": 10, "NOVEMBER": 11, "DECEMBER": 12 }
    list_bulan = list(bulan_map.keys())
    
    pilih_bulan = st.selectbox("Pilih Bulan Laporan:", list_bulan, index=3)

    tahun_sekarang = datetime.datetime.now().year
    bulan_angka = bulan_map[pilih_bulan]
    jumlah_hari_bulan_ini = calendar.monthrange(tahun_sekarang, bulan_angka)[1]

    sheet_id = DATABASE_ID.get(pilih_bulan, "")
    sheet_name = f"LAPORAN FP BE {pilih_bulan}"
    target_month_idx = bulan_angka 

    st.info(f"Target Tab: **{sheet_name}**")

    st.divider()
    st.header("🎯 Target Setting")
    target_daily = st.number_input("Target Harian (Ton/Hari):", value=45.0, step=1.0)
    
    target_monthly = target_daily * jumlah_hari_bulan_ini
    st.caption(f"Target Bulanan ({jumlah_hari_bulan_ini} Hari): **{target_monthly:,.0f} Ton**")
    
    st.divider()
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("🔄 REFRESH", type="primary"):
            st.cache_data.clear()
            st.rerun()
    with col_btn2:
        if st.button("🔒 LOGOUT"):
            st.session_state["logged_in"] = False
            st.rerun()

# ==========================================
# 🖼️ HEADER
# ==========================================
st.markdown('<div class="header-container">', unsafe_allow_html=True)
col_logo, col_teks = st.columns([1.2, 5], gap="large")
with col_logo:
    try:
        try: st.image("image_0.png", use_container_width=True)
        except: 
            try: st.image("image_0.jpg", use_container_width=True)
            except: st.info("Logo")
    except: st.error("Error Logo")
    st.markdown("""<style>[data-testid="stImage"] img {border-radius: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);}</style>""", unsafe_allow_html=True)

with col_teks:
    st.markdown('<div class="main-header">FACTORY OPERATION DASHBOARD</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header"> <b>{sheet_name}</b> | Production, Quality & Efficiency</div>', unsafe_allow_html=True)
    st.markdown('<div class="dev-credit">✨ Dev : Mahesya</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)
st.divider()

# ==========================================
# 📘 KAMUS SPEK (RENTANG pH DIPERBARUI SESUAI PERMINTAAN)
# ==========================================
KAMUS_SPEK_PH = { 
    "Z 125": [3.0, 5.0], 
    "Z 211": [3.5, 6.0], 
    "Z 211 SC": [5.0, 6.5], 
    "Z 221 S": [4.0, 7.0], 
    "Z 221": [4.0, 7.0], 
    "Z 127": [4.0, 7.0], 
    "Z 301": [4.0, 7.0] 
}

# ==========================================
# 2. MESIN PEMBACA DATA
# ==========================================
@st.cache_data
def load_data(id, sheet_name_input, expected_month=None, expected_year=None):
    if not id: return None

    if sheet_name_input:
        nama_sheet_aman = urllib.parse.quote(sheet_name_input)
        url = f'https://docs.google.com/spreadsheets/d/{id}/gviz/tq?tqx=out:csv&sheet={nama_sheet_aman}'
    else:
        url = f'https://docs.google.com/spreadsheets/d/{id}/export?format=csv'
        
    try:
        df = pd.read_csv(url, header=None, dtype=str, keep_default_na=False)
        header_row = -1
        for i in range(min(20, len(df))):
            row_str = " ".join(df.iloc[i].astype(str).tolist()).upper()
            if "DATE" in row_str and "FLOW" in row_str:
                header_row = i
                break
        
        if header_row == -1: return None 
        
        df_clean = df.iloc[header_row + 1:].copy()
        if df_clean.shape[1] < 15: return None 

        df_clean = df_clean.iloc[:, :15] 
        df_clean.columns = ["DATE", "FLOW", "MOIST_IN", "PRODUCT", "BATCH", "MOIST_FINISH_PRODUCT", "PH", "DENSITY", "PARTICLE_SIZE", "ACID_CONTENT", "ACIDITY", "SURFACE_AREA", "BP_2_PERCENT", "STD_BP_2_PERCENT", "KETERANGAN"]
        
        df_clean["DATE"] = df_clean["DATE"].astype(str).str.strip().replace("", None)
        df_clean["DATE"] = df_clean["DATE"].ffill()
        df_clean = df_clean[~df_clean["DATE"].astype(str).str.contains("Total|Average|Month", case=False, na=False)]
        df_clean = df_clean[df_clean["DATE"].notna()]
        
        if expected_year:
            def fix_year(d_str):
                try:
                    dt = pd.to_datetime(d_str, errors='coerce')
                    if pd.notna(dt):
                        bulan_indo = {1:'Januari', 2:'Februari', 3:'Maret', 4:'April', 5:'Mei', 6:'Juni', 7:'Juli', 8:'Agustus', 9:'September', 10:'Oktober', 11:'November', 12:'Desember'}
                        return f"{dt.day} {bulan_indo[dt.month]} {expected_year}"
                except: pass
                return d_str
            
            df_clean["DATE"] = df_clean["DATE"].apply(fix_year)

        numeric_cols = ["FLOW", "MOIST_IN", "BATCH", "MOIST_FINISH_PRODUCT", "PH", "DENSITY", "PARTICLE_SIZE", "ACID_CONTENT", "ACIDITY", "SURFACE_AREA"]
        def clean_num(x):
            try: return float(str(x).replace(',', '.').strip())
            except: return 0.0
        for col in numeric_cols:
            df_clean[col] = df_clean[col].apply(clean_num)
        
        df_clean = df_clean[df_clean["BATCH"] > 0]
        return df_clean
    except:
        return None

# ==========================================
# 🧾 FUNGSI PDF GENERATOR (VERSI 1 HALAMAN PRESISI)
# ==========================================
def create_pdf(sheet_name, df_pdf, total_prod, achievement, forecast_text):
    
    def safe_text(text):
        text_str = str(text)
        text_str = text_str.replace('🚀', '').replace('⚠️', '').replace('📉', '').replace('✅', '').replace('**', '')
        return text_str.encode('latin-1', 'replace').decode('latin-1')

    class PDF(FPDF):
        def header(self):
            # LOGO KIRI ATAS
            try:
                self.image("logo_laporan_bulanan.png", 10, 8, 22)
            except:
                pass
            
            # KOP SURAT
            self.set_font('Arial', 'B', 15)
            self.set_text_color(20, 50, 90) 
            self.cell(26) # Jarak dari Logo agar pas
            self.cell(0, 6, safe_text('PT. SWASA - BLEACHING EARTH DIVISION'), 0, 1, 'L')
            
            self.set_font('Arial', '', 8)
            self.set_text_color(70, 70, 70) 
            self.cell(26)
            self.cell(0, 4, safe_text('Alamat: Kp Cibatu Jati RT.004 RW.002, Kelurahan Cibatu, Kecamatan Cikembar, Kabupaten Sukabumi, Jawa Barat'), 0, 1, 'L')
            
            self.cell(26)
            self.cell(0, 4, safe_text('Email: swsbleaching@zenith-be.com | Telp: (+62) 21 6531 0166'), 0, 1, 'L')
            
            # --- FIX GARIS BERTUMPUK LOGO ---
            # Posisi Y diturunkan ke 31 agar aman persis di bawah logo
            self.set_draw_color(0, 91, 234) 
            self.set_line_width(0.8)
            self.line(10, 31, 200, 31)
            
            self.set_draw_color(0, 0, 0) 
            self.set_line_width(0.2)
            self.line(10, 32.5, 200, 32.5)
            self.ln(11) # Jarak agar Judul tidak nempel garis
            
            # JUDUL LAPORAN
            self.set_font('Arial', 'B', 11)
            self.set_text_color(0, 0, 0)
            self.cell(0, 5, safe_text('LAPORAN HASIL ANALISA QUALITY CONTROL'), 0, 1, 'C')
            
            self.set_font('Arial', 'B', 9)
            bulan_str = sheet_name.replace("LAPORAN FP BE ", "")
            self.cell(0, 5, safe_text(f'PERIODE: {bulan_str}'), 0, 1, 'C')
            self.ln(4)

        # Footer Dihapus Pagenumbernya agar tidak memakan limit bawah (Muat 1 halaman)
        def footer(self):
            self.set_y(-8)
            self.set_font('Arial', 'I', 6)
            self.set_text_color(150, 150, 150)
            self.cell(0, 10, safe_text('Generated by Mahesya System Dashboard'), 0, 0, 'R')

    pdf = PDF()
    
    # --- PENGATURAN MARGIN AGAR PAS 1 HALAMAN ---
    pdf.set_margins(10, 10, 10)
    pdf.set_auto_page_break(auto=True, margin=10) # Set margin bawah jadi minimal
    pdf.add_page()
    
    # KOTAK RINGKASAN TOTAL PRODUKSI
    pdf.set_font('Arial', 'B', 8)
    pdf.set_text_color(0, 0, 0)
    pdf.set_fill_color(240, 248, 255) 
    pdf.set_draw_color(200, 200, 200)
    pdf.cell(0, 5, safe_text(f'   Total Production: {total_prod:,.1f} Ton   |   Target Achievement: {achievement:.1f}%'), 1, 1, 'L', fill=True)
    pdf.ln(2)
    
    # TABEL HEADER (KOLOM BIRU)
    pdf.set_font('Arial', 'B', 7)
    pdf.set_fill_color(0, 91, 234) 
    pdf.set_text_color(255, 255, 255) 
    pdf.set_draw_color(180, 180, 180) 
    
    # Pengaturan Lebar Kolom
    cols = [
        ("NO", 8), ("TANGGAL", 25), ("PROD NAME", 25), ("BATCH(KG)", 18), 
        ("RM WATER", 20), ("WATER (%)", 20), ("PH", 15), 
        ("DENSITY", 19), ("PARTICLE", 20), ("ACIDITY", 20)
    ]
    
    for col_name, width in cols:
        pdf.cell(width, 6, safe_text(col_name), 1, 0, 'C', fill=True)
    pdf.ln()
    
    # ISI TABEL DATA (ZEBRA STRIPING + KOMPRESI BARIS)
    pdf.set_font('Arial', '', 6.5)
    pdf.set_text_color(0, 0, 0)
    
    # Tinggi baris tabel dibuat 4.8 pixel agar menjamin 31 Hari MUAT di 1 Lembar (A4)
    row_height = 4.8 
    
    if df_pdf is not None and not df_pdf.empty:
        fill_bg = False
        for i, row in df_pdf.reset_index(drop=True).iterrows():
            if fill_bg:
                pdf.set_fill_color(245, 245, 245) 
            else:
                pdf.set_fill_color(255, 255, 255) 
                
            pdf.cell(cols[0][1], row_height, str(i+1), 1, 0, 'C', fill=True)
            pdf.cell(cols[1][1], row_height, safe_text(row['DATE']), 1, 0, 'C', fill=True)
            pdf.cell(cols[2][1], row_height, safe_text(row['PRODUCT']), 1, 0, 'C', fill=True)
            pdf.cell(cols[3][1], row_height, f"{row['BATCH']:,.0f}", 1, 0, 'C', fill=True)
            pdf.cell(cols[4][1], row_height, f"{row['MOIST_IN']:.2f}%", 1, 0, 'C', fill=True)
            pdf.cell(cols[5][1], row_height, f"{row['MOIST_FINISH_PRODUCT']:.2f}%", 1, 0, 'C', fill=True)
            pdf.cell(cols[6][1], row_height, f"{row['PH']:.2f}", 1, 0, 'C', fill=True)
            pdf.cell(cols[7][1], row_height, f"{row['DENSITY']:.4f}", 1, 0, 'C', fill=True)
            pdf.cell(cols[8][1], row_height, f"{row['PARTICLE_SIZE']:.2f}%", 1, 0, 'C', fill=True)
            pdf.cell(cols[9][1], row_height, f"{row['ACIDITY']:.3f}", 1, 0, 'C', fill=True)
            pdf.ln()
            
            fill_bg = not fill_bg 
    else:
        pdf.cell(sum([c[1] for c in cols]), 10, "Tidak ada data yang tersedia untuk bulan ini.", 1, 1, 'C')
        
    # TANDA TANGAN (Lebih Naik ke Atas & Kanan)
    pdf.ln(4)
    pdf.set_font('Arial', '', 7.5)
    pdf.set_text_color(0, 0, 0)
    
    # X diset ke 130 agar posisi tanda tangan pas di kanan bawah
    pdf.set_x(130)
    pdf.cell(60, 4, safe_text(f'Dicetak pada: {datetime.datetime.now().strftime("%d-%m-%Y")}'), 0, 1, 'C')
    pdf.set_x(130)
    pdf.cell(60, 4, safe_text('Admin QC,'), 0, 1, 'C')
    
    # Jarak untuk Tanda Tangan disesuaikan agar tidak overpage
    pdf.ln(10) 
    
    pdf.set_x(130)
    pdf.cell(60, 4, '(______________________)', 0, 1, 'C')

    return pdf.output(dest='S').encode('latin-1')

# ==========================================
# 3. DASHBOARD VISUALIZATION
# ==========================================
if sheet_id:
    df = load_data(sheet_id, sheet_name, target_month_idx, tahun_sekarang)
    
    total_prod_ton = 0; total_flow = 0; yield_prod = 0; losses = 0; achievement = 0
    avg_density = 0; avg_part_size = 0; avg_surface = 0; avg_min = 0; avg_fp = 0
    avg_ph = 0; avg_acid = 0; avg_acidity = 0
    data_tersedia = False

    if df is not None and not df.empty:
        data_tersedia = True
        total_prod_kg = df['BATCH'].sum()
        total_prod_ton = total_prod_kg / 1000
        total_flow = df['FLOW'].sum() 
        yield_prod = (total_prod_kg / total_flow * 100) if total_flow > 0 else 0
        losses = 100 - yield_prod
        achievement = (total_prod_ton / target_monthly * 100) if target_monthly > 0 else 0
        avg_density = df[df['DENSITY']>0]['DENSITY'].mean()
        avg_part_size = df[df['PARTICLE_SIZE']>0]['PARTICLE_SIZE'].mean()
        avg_surface = df[df['SURFACE_AREA']>0]['SURFACE_AREA'].mean()
        avg_min = df[df['MOIST_IN']>0]['MOIST_IN'].mean()
        avg_fp = df[df['MOIST_FINISH_PRODUCT']>0]['MOIST_FINISH_PRODUCT'].mean() 
        avg_ph = df[df['PH']>0]['PH'].mean()
        avg_acid = df[df['ACID_CONTENT']>0]['ACID_CONTENT'].mean()
        avg_acidity = df[df['ACIDITY']>0]['ACIDITY'].mean()

    # KPI GRID
    st.markdown("##### 🏗️ Production & Physical Properties")
    c1, c2, c3, c4, c5 = st.columns(5)
    def fmt(val, dec=1): return f"{val:,.{dec}f}" if data_tersedia else "-"
    def fmt_int(val): return f"{val:,.0f}" if data_tersedia else "-"

    c1.markdown(f'<div class="kpi-card border-prod"><div class="kpi-title">Total Production</div><div class="kpi-value">{fmt(total_prod_ton)}</div><div class="kpi-unit">Ton</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="kpi-card border-prod"><div class="kpi-title">Total Flow</div><div class="kpi-value">{fmt_int(total_flow)}</div><div class="kpi-unit">Kg Input</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="kpi-card border-phys"><div class="kpi-title">Avg Density</div><div class="kpi-value">{fmt(avg_density, 4)}</div><div class="kpi-unit">g/ml</div></div>', unsafe_allow_html=True)
    c4.markdown(f'<div class="kpi-card border-phys"><div class="kpi-title">Avg Particle Size</div><div class="kpi-value">{fmt(avg_part_size, 2)}</div><div class="kpi-unit">%</div></div>', unsafe_allow_html=True)
    c5.markdown(f'<div class="kpi-card border-phys"><div class="kpi-title">Avg Surface Area</div><div class="kpi-value">{fmt_int(avg_surface)}</div><div class="kpi-unit">m²/g</div></div>', unsafe_allow_html=True)
    
    st.markdown("##### 🧪 Chemical & Quality Control")
    c6, c7, c8, c9, c10 = st.columns(5)
    c6.markdown(f'<div class="kpi-card border-qual"><div class="kpi-title">Avg Moist Input</div><div class="kpi-value">{fmt(avg_min, 2)}</div><div class="kpi-unit">%</div></div>', unsafe_allow_html=True)
    c7.markdown(f'<div class="kpi-card border-qual"><div class="kpi-title">Avg Moist Finish Product</div><div class="kpi-value">{fmt(avg_fp, 2)}</div><div class="kpi-unit">%</div></div>', unsafe_allow_html=True)
    c8.markdown(f'<div class="kpi-card border-chem"><div class="kpi-title">Avg pH</div><div class="kpi-value">{fmt(avg_ph, 2)}</div><div class="kpi-unit">Scale</div></div>', unsafe_allow_html=True)
    c9.markdown(f'<div class="kpi-card border-chem"><div class="kpi-title">Avg Acid Content</div><div class="kpi-value">{fmt(avg_acid, 3)}</div><div class="kpi-unit">%</div></div>', unsafe_allow_html=True)
    c10.markdown(f'<div class="kpi-card border-chem"><div class="kpi-title">Avg Acidity</div><div class="kpi-value">{fmt(avg_acidity, 3)}</div><div class="kpi-unit">mgKOH/g</div></div>', unsafe_allow_html=True)
    
    st.divider()

    if data_tersedia:
        c_a, c_b = st.columns(2)
        with c_a:
            st.subheader("🥧 Product Composition")
            df_pie = df.groupby('PRODUCT')['BATCH'].sum().reset_index()
            fig_pie = px.pie(df_pie, values='BATCH', names='PRODUCT', hole=0.4, color_discrete_sequence=px.colors.qualitative.Bold)
            st.plotly_chart(fig_pie, use_container_width=True)
        with c_b:
            st.subheader("📈 Moisture Trend (Input vs Finish Product)")
            fig_line = px.line(df, x='DATE', y=['MOIST_IN', 'MOIST_FINISH_PRODUCT'], markers=True)
            st.plotly_chart(fig_line, use_container_width=True)

        st.divider()
        col_ai, col_forecast = st.columns(2)
        
        ai_messages = []
        df_high_moist = df[df['MOIST_FINISH_PRODUCT'] > 15.0]
        if not df_high_moist.empty:
            for index, row in df_high_moist.iterrows():
                ai_messages.append(f"⚠️ **Moisture Alert:** {row['MOIST_FINISH_PRODUCT']}% pada {row['DATE']}.")
        if yield_prod < 90.0: ai_messages.append(f"📉 **Yield Low:** {yield_prod:.1f}% (Target >90%).")

        with col_ai:
            st.subheader("🤖 AI Analyst")
            if ai_messages:
                st.markdown('<div style="background-color: #fff3cd; padding: 15px; border-radius: 10px; border-left: 5px solid #e74c3c;">', unsafe_allow_html=True)
                for msg in ai_messages: st.markdown(f"- {msg}")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.success("✅ Operational Status: Stable & Optimal.")

        forecast_msg = ""
        with col_forecast:
            st.subheader("🔮 Production Forecast")
            try:
                days_run = len(df['DATE'].unique())
                avg_daily_prod = total_prod_ton / days_run if days_run > 0 else 0
                
                total_days_in_month = jumlah_hari_bulan_ini 
                
                remaining_days = total_days_in_month - days_run
                if remaining_days < 0: remaining_days = 0
                
                projected_total = total_prod_ton + (avg_daily_prod * remaining_days)
                gap = projected_total - target_monthly
                
                if gap >= 0:
                    bg_color = "#2ecc71"
                    forecast_msg = f"🚀 **ON TRACK!** Dengan rata-rata **{avg_daily_prod:.1f} Ton/Hari**, estimasi total akhir bulan adalah **{projected_total:,.0f} Ton**.\n\nAnda akan melampaui target sebesar **+{gap:,.0f} Ton**."
                else:
                    bg_color = "#e74c3c"
                    shortfall = abs(gap)
                    req_rate = (target_monthly - total_prod_ton) / remaining_days if remaining_days > 0 else 0
                    forecast_msg = f"⚠️ **RISK OF MISSING TARGET.** Estimasi total hanya **{projected_total:,.0f} Ton** (Kurang {shortfall:,.0f} Ton).\n\nUntuk mengejar target, genjot produksi menjadi **{req_rate:.1f} Ton/Hari** untuk sisa {remaining_days} hari."

                st.markdown(f'<div class="forecast-box" style="background-color: {bg_color};">{forecast_msg}</div>', unsafe_allow_html=True)
            
            except Exception as e:
                st.warning("Data belum cukup untuk forecasting.")
                forecast_msg = "Data insufficient for forecasting."

        with st.sidebar:
            st.divider()
            st.markdown("### 📄 Export Report")
            if st.button("Generate PDF Report"):
                try:
                    pdf_bytes = create_pdf(sheet_name, df, total_prod_ton, achievement, forecast_msg)
                    b64 = base64.b64encode(pdf_bytes).decode()
                    href = f'<a href="data:application/octet-stream;base64,{b64}" download="Laporan_Pabrik_{sheet_name}.pdf" style="text-decoration:none;"><button style="width:100%; padding:10px; background-color:#e74c3c; color:white; border:none; border-radius:5px; cursor:pointer;">📥 DOWNLOAD PDF SEKARANG</button></a>'
                    st.markdown(href, unsafe_allow_html=True)
                    st.success("PDF Ready! Klik tombol merah di atas.")
                except Exception as e:
                    st.error(f"Gagal membuat PDF. Error Detail: {e}")

        st.divider()
        st.subheader("🚀 Production Efficiency & Targets")
        ec1, ec2, ec3 = st.columns([1, 1, 2])
        with ec1:
            fig_yield = go.Figure(go.Indicator(mode = "gauge+number", value = yield_prod, title = {'text': "Yield Production (%)"}, gauge = {'axis': {'range': [None, 100]}, 'bar': {'color': "#2ecc71"}, 'steps': [{'range': [0, 50], 'color': "#ff7675"}, {'range': [50, 80], 'color': "#ffeaa7"}], 'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': 90}}))
            fig_yield.update_layout(height=300, margin=dict(t=50, b=10))
            st.plotly_chart(fig_yield, use_container_width=True)
        with ec2:
            fig_loss = go.Figure(go.Indicator(mode = "gauge+number", value = losses, title = {'text': "Losses (%)"}, gauge = {'axis': {'range': [None, 100]}, 'bar': {'color': "#e74c3c"}, 'steps': [{'range': [0, 10], 'color': "#55efc4"}, {'range': [10, 30], 'color': "#ffeaa7"}], 'threshold': {'line': {'color': "black", 'width': 4}, 'thickness': 0.75, 'value': 5}}))
            fig_loss.update_layout(height=300, margin=dict(t=50, b=10))
            st.plotly_chart(fig_loss, use_container_width=True)
        with ec3:
            fig_target = go.Figure()
            fig_target.add_trace(go.Bar(x=[total_prod_ton], y=['Achievement'], orientation='h', name='Actual', marker_color='#005bea', text=[f"{total_prod_ton:,.0f} T"], textposition='auto'))
            fig_target.add_trace(go.Bar(x=[target_monthly], y=['Achievement'], orientation='h', name='Monthly Target', marker_color='#ecf0f1', marker_line_color='#95a5a6', marker_line_width=2, opacity=0.6, text=[f"Target: {target_monthly:,.0f} T"], textposition='outside'))
            
            fig_target.update_layout(title=f"Target: {target_daily} T/Day × {jumlah_hari_bulan_ini} Days = {target_monthly:,.0f} Ton", barmode='overlay', xaxis_title="Tonase", height=300, margin=dict(t=50, b=10))
            st.plotly_chart(fig_target, use_container_width=True)

    else:
        st.markdown(
            f"""
            <div class="empty-state">
                <h3 style="color:#bdc3c7;">Waiting for Data...</h3>
                <p>Grafik dan Analisa akan muncul otomatis setelah data bulan <b>{sheet_name.split(' ')[-1]}</b> tersedia.</p>
            </div>
            """, unsafe_allow_html=True
        )

    st.divider()
    st.subheader(f"🚥 Detailed Quality Control Log: {sheet_name}")
    
    if data_tersedia:
        df_display = df
    else:
        cols = ["DATE", "FLOW", "MOIST_IN", "PRODUCT", "BATCH", "MOIST_FINISH_PRODUCT", "PH", "DENSITY", "PARTICLE_SIZE", "ACID_CONTENT", "ACIDITY", "SURFACE_AREA", "BP_2_PERCENT", "STD_BP_2_PERCENT", "KETERANGAN"]
        df_display = pd.DataFrame(columns=cols)

    def qc_logic(row):
        if not data_tersedia: return [''] * len(row)
        
        BASE_STYLE = 'background-color: #ffffff; color: #212529;'
        styles = [BASE_STYLE] * len(row)
        
        prod = str(row['PRODUCT']).upper()
        m_in, m_fp, ph, dens, ps, acid_c, acidity, sa = row['MOIST_IN'], row['MOIST_FINISH_PRODUCT'], row['PH'], row['DENSITY'], row['PARTICLE_SIZE'], row['ACID_CONTENT'], row['ACIDITY'], row['SURFACE_AREA']
        
        GREEN = 'background-color: #d4edda; color: #155724; font-weight: bold;'
        YELLOW = 'background-color: #fff3cd; color: #856404; font-weight: bold;'
        RED = 'background-color: #f8d7da; color: #721c24; font-weight: bold;'
        
        # Moist IN
        if m_in >= 40.0: styles[2] = RED
        elif 38.0 <= m_in <= 39.9: styles[2] = YELLOW
        elif m_in > 0 and m_in <= 37.9: styles[2] = GREEN
        
        # Moist Finish Product
        if m_fp > 15.00: styles[5] = RED
        elif 13.51 <= m_fp <= 15.00: styles[5] = YELLOW
        elif 8.00 <= m_fp <= 13.50: styles[5] = GREEN
        elif 5.00 <= m_fp <= 7.99: styles[5] = YELLOW
        elif m_fp > 0 and m_fp < 5.00: styles[5] = RED
        
        # pH
        if prod:
            if "Z 211 SC" in prod and ph > 0:
                if 5.0 <= ph <= 6.5: styles[6] = GREEN
                elif 6.51 <= ph <= 7.0: styles[6] = YELLOW
                else: styles[6] = RED
            else:
                spek = None
                for k, v in KAMUS_SPEK_PH.items():
                    if k in prod and k != "Z 211 SC":
                        spek = v; break
                if spek and ph > 0:
                    if spek[0] <= ph <= spek[1]: styles[6] = GREEN
                    else: styles[6] = RED
        
        # Density
        if dens >= 0.70: styles[7] = RED
        elif 0.621 <= dens <= 0.699: styles[7] = YELLOW
        elif dens > 0 and dens <= 0.620: styles[7] = GREEN
        
        # Particle Size
        if ps >= 90.0: styles[8] = YELLOW
        elif 80.0 <= ps <= 89.9: styles[8] = GREEN
        elif 75.1 <= ps <= 79.9: styles[8] = YELLOW
        elif ps > 0 and ps <= 75.0: styles[8] = RED
        
        # Acid Content
        if acid_c > 0:
            if acid_c > 0.5: styles[9] = RED
            else: styles[9] = GREEN
            
        # Acidity
        if acidity > 0:
            if "211" in prod:
                if acidity <= 2.0: styles[10] = GREEN
                else: styles[10] = RED
            elif "125" in prod:
                if acidity <= 4.0: styles[10] = GREEN
                else: styles[10] = RED
                
        # Surface Area
        if sa > 0:
            if sa > 279.0: styles[11] = GREEN
            elif 275.0 <= sa <= 279.0: styles[11] = YELLOW
            elif sa < 275.0: styles[11] = RED
            
        return styles

    if data_tersedia:
        st.dataframe(df_display.style.apply(qc_logic, axis=1).format({"FLOW": "{:,.0f}", "MOIST_IN": "{:.2f}%", "BATCH": "{:,.0f}", "MOIST_FINISH_PRODUCT": "{:.2f}%", "PH": "{:.2f}", "DENSITY": "{:.4f}", "PARTICLE_SIZE": "{:.2f}%", "ACID_CONTENT": "{:.3f}%", "ACIDITY": "{:.3f}", "SURFACE_AREA": "{:.0f}"}), use_container_width=True)
    else:
        st.dataframe(df_display, use_container_width=True)
        st.caption("Data belum tersedia. Tabel di atas adalah template kolom yang akan diisi.")
