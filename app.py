import streamlit as st
import pandas as pd
from fpdf import FPDF
import base64

# Sayfa yapýlandýrmasý
st.set_page_config(page_title="Panel Market", layout="wide", page_icon="??")

# --- ÞÝFRE KORUMASI (Giriþ Ekraný) ---
def check_password():
    """Giriþ doðrulamasý yapar. True ise uygulama çalýþýr."""
    if "password_correct" not in st.session_state:
        st.session_state["password_correct"] = False

    if st.session_state["password_correct"]:
        return True

    st.title("?? Panel Market Maliyet Uygulamasý - Giriþ")
    password = st.text_input("Þirket Giriþ Þifresini Giriniz:", type="password")
    
    # Þifreyi kendinize göre deðiþtirebilirsiniz (Örn: "panelmarket2026")
    if password == "panel123":
        st.session_state["password_correct"] = True
        st.rerun()
    elif password != "":
        st.error("? Hatalý þifre girdiniz. Lütfen tekrar deneyin.")
    return False

# Eðer þifre doðru girilmemiþse uygulamayý burada durdur
if not check_password():
    st.stop()

# --- PDF ÜRETME SÝHÝRBAZI ---
class PDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 15)
        self.cell(0, 10, 'PANEL MARKET TEKLIF VE MALIYET FORMU', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, 'Bu belge Panel Market uygulamasi tarafindan otomatik uretilmistir.', 0, 0, 'C')

def generate_pdf(proje_tipi, metraj, df, toplam_usd):
    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=10)
    
    # Genel Bilgiler
    pdf.set_font("Helvetica", 'B', 12)
    pdf.cell(0, 10, f"Proje Tipi: {proje_tipi}", 0, 1)
    pdf.cell(0, 10, f"Toplam Metraj: {metraj} m2", 0, 1)
    pdf.ln(5)
    
    # Tablo Baþlýklarý
    pdf.set_font("Helvetica", 'B', 10)
    pdf.cell(70, 8, "Malzeme / Hizmet", 1)
    pdf.cell(40, 8, "Birim Fiyat (USD)", 1)
    pdf.cell(40, 8, "Toplam (USD)", 1)
    pdf.ln()
    
    # Tablo Satýrlarý
    pdf.set_font("Helvetica", size=10)
    for index, row in df.iterrows():
        pdf.cell(70, 8, str(row['Malzeme/Hizmet']), 1)
        pdf.cell(40, 8, f"{row['Birim Fiyat (USD)']:.3f} $", 1)
        pdf.cell(40, 8, f"{row['Toplam (USD)']:.2f} $", 1)
        pdf.ln()
        
    pdf.ln(10)
    pdf.set_font("Helvetica", 'B', 12)
    pdf.cell(0, 10, f"GENEL TOPLAM: {toplam_usd:,.2f} USD", 0, 1)
    
    return pdf.output(dest='S').encode('latin1')

# --- UYGULAMA ANA EKRANI ---
st.title("?? Panel Market Maliyet & Sipariþ Yönetim Paneli")

# Excel'deki sekmeleri simüle eden arayüz
tab1, tab2, tab3 = st.tabs(["?? Çatý & Cephe Maliyet", "?? Aksesuar Sipariþ Kilo", "?? Panel Boylandýrma"])

with tab1:
    st.header("Maliyet Hesaplama")
    proje_tipi = st.selectbox("Proje Tipi Seçiniz", ["ÇATI MALÝYETÝ", "CEPHE MALÝYETÝ"])
    metraj = st.number_input("Toplam Alan (m²)", min_value=1.0, value=100.0, step=10.0)
    
    # Excel'den okunan birim fiyatlar
    if "ÇATI" in proje_tipi:
        brm_fiyatlar = {
            "ÇATI PANELÝ": 25.0, "AKSESUAR": 0.65, "NAKLÝYE": 1.15, "ÇATI ÝÞÇÝLÝK": 1.15, "VÝNÇ": 1.00,
            "MANLÝFT": 0.10, "ÇATI VÝDASI": 0.15, "DÝKÝÞ VÝDASI": 0.09, "20x20 SÜNGER": 0.10,
            "40x40 SÜNGER": 0.16, "TAÞ YÜNÜ": 0.025, "SÝLÝKON & BALY": 0.015, "SGK": 0.75,
            "MAKKAP UCU": 0.01, "BÜRO GÝDERLERÝ": 0.25, "ÝSG GÝDERLERÝ": 0.15
        }
    else:
        brm_fiyatlar = {
            "CEPHE PANELÝ": 24.50, "AKSESUAR": 0.60, "NAKLÝYE": 1.10, "CEPHE ÝÞÇÝLÝK": 1.20, "VÝNÇ": 1.00,
            "MANLÝFT": 0.10, "CEPHE VÝDASI": 0.12, "DÝKÝÞ VÝDASI": 0.09, "KÖPÜK": 0.08, "SÝLÝKON": 0.02,
            "SGK": 0.75, "BÜRO GÝDERLERÝ": 0.25, "ÝSG GÝDERLERÝ": 0.15
        }
        
    maliyet_data = []
    toplam_usd = 0.0
    for malz, brm in brm_fiyatlar.items():
        toplam = metraj * brm
        toplam_usd += toplam
        maliyet_data.append({"Malzeme/Hizmet": malz, "Birim Fiyat (USD)": brm, "Toplam (USD)": toplam})
        
    df_maliyet = pd.DataFrame(maliyet_data)
    st.dataframe(df_maliyet.style.format({"Birim Fiyat (USD)": "{:.3f} $", "Toplam (USD)": "{:.2f} $"}))
    
    st.metric(label="?? Proje Toplam Maliyeti (USD)", value=f"{toplam_usd:,.2f} $")
    
    # --- PDF ÇIKTISI BUTONU ---
    pdf_bytes = generate_pdf(proje_tipi, metraj, df_maliyet, toplam_usd)
    st.download_button(
        label="?? Teklif PDF Raporu Ýndir",
        data=pdf_bytes,
        file_name="Panel_Market_Teklif.pdf",
        mime="application/pdf"
    )

with tab2:
    st.header("?? Aksesuar Sipariþ Kilo Hesaplama")
    st.caption("Excel Formülü: (Metal * En * Boy * Adet * 7.85) / 1.000.000")
    
    aksesuarlar = ["ÜST MAHYA", "ALT MAHYA", "SIVA DÝBÝ", "DERE AKSESUARI", "BÝTÝM AKSESUARI"]
    siparis_listesi = []
    
    for aks in aksesuarlar:
        col1, col2, col3, col4 = st.columns(4)
        with col1: metal = st.number_input(f"{aks} Metal (mm)", value=0.5, step=0.05, key=f"m_{aks}")
        with col2: en = st.number_input(f"{aks} En (mm)", value=600 if "MAHYA" in aks else 400, key=f"e_{aks}")
        with col3: boy = st.number_input(f"{aks} Boy (mm)", value=3000, key=f"b_{aks}")
        with col4: adet = st.number_input(f"{aks} Adet", value=0, step=1, key=f"a_{aks}")
        
        kg = (metal * en * boy * adet * 7.85) / 1000000 if adet > 0 else 0.0
        if adet > 0:
            siparis_listesi.append({"Aksesuar": aks, "Adet": adet, "Miktar (Kg)": kg})
            
    if siparis_listesi:
        df_siparis = pd.DataFrame(siparis_listesi)
        st.subheader("?? Üretim Sipariþ Listesi")
        st.dataframe(df_siparis)
        st.success(f"?? Toplam Aksesuar Aðýrlýðý: {df_siparis['Miktar (Kg)'].sum():.2f} kg")

with tab3:
    st.header("?? Panel Boylandýrma Modülü")
    col1, col2 = st.columns(2)
    with col1: b_adet = st.number_input("Boylandýrma Adeti", min_value=1, value=10)
    with col2: b_boy = st.number_input("Panel Boyu (Metre)", min_value=0.1, value=6.0, step=0.5)
    st.info(f"?? Toplam Ýmalat Metrajý: {b_adet * b_boy:.2f} Metretül")