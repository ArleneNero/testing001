from pathlib import Path
import streamlit as st
from logic import extract_invoice

st.title("Invoice Extractor (Task 2 Opsi A)")
data_dir = Path(__file__).parent / "data"
files = sorted(p.name for p in data_dir.glob("*.txt"))

pilihan = st.selectbox("Pilih contoh invoice:", ["(Ketik manual)"] + files)
default_teks = (data_dir / pilihan).read_text(encoding="utf-8") if pilihan != "(Ketik manual)" else ""
teks = st.text_area("Isi teks invoice:", value=default_teks, height=200)

if st.button("Extract"):
    hasil = extract_invoice(teks)
    st.caption(f"Mode: {hasil['mode']}")
    if hasil["warnings"]:
        st.warning(hasil["warnings"])
    st.json(hasil["data"])