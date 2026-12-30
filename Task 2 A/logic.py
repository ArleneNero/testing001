import os, re, json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

def _cari(pola: str, teks: str):
    m = re.search(pola, teks, re.IGNORECASE)
    return m.group(1).strip() if m else None

def extract_with_regex(teks: str) -> dict:
    return {
        "invoice_number": _cari(r"Invoice\s*(?:Number|No\.?)\s*:\s*(.+)", teks),
        "vendor_name":    _cari(r"Vendor\s*:\s*(.+)", teks),
        "invoice_date":   _cari(r"Invoice\s*Date\s*:\s*([0-9/-]+)", teks),
        "due_date":       _cari(r"Due\s*Date\s*:\s*([0-9/-]+)", teks),
        "currency":       _cari(r"Total(?:\s*Amount)?\s*:\s*(IDR|USD|SGD|Rp|\$)", teks),
        "total_amount":   _cari(r"Total(?:\s*Amount)?\s*:\s*(?:IDR|USD|SGD|Rp|\$)?\s*([0-9.,-]+)", teks),
    }

def fill_missing_with_gemini(teks: str, hasil_regex: dict) -> tuple[dict, str]:
    api_key = os.getenv("GEMINI_API_KEY")
    kosong = [k for k, v in hasil_regex.items() if v is None]
    if not kosong or not api_key:
        return hasil_regex, "regex_only"

    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        prompt = (
            f"Ekstrak field ini dari teks invoice: {kosong}. "
            "Kembalikan JSON saja. Jika tidak ada di teks, wajib isi null (jangan menebak).\n\n"
            f"Teks:\n{teks}"
        )
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        resp = client.models.generate_content(model=model_name, contents=prompt)
        tambahan = json.loads(resp.text.strip().removeprefix("```json").removesuffix("```"))
        gabung = {**hasil_regex, **{k: tambahan.get(k) for k in kosong}}
        return gabung, "hybrid_gemini"
    except Exception:
        return hasil_regex, "regex_fallback_error"

def _parse_tanggal(val):
    if not val:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(str(val).strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None

def validate_invoice(data: dict) -> tuple[dict, list[str]]:
    warnings = []
    out = dict(data)

    # Normalisasi mata uang
    curr_map = {"RP": "IDR", "$": "USD", "IDR": "IDR", "USD": "USD", "SGD": "SGD"}
    raw_curr = str(out.get("currency") or "").upper().strip()
    out["currency"] = curr_map.get(raw_curr) if raw_curr else None

    # Validasi tanggal
    for col in ("invoice_date", "due_date"):
        if out.get(col) is not None:
            parsed = _parse_tanggal(out[col])
            if parsed is None:
                warnings.append(f"{col} tidak valid: {out[col]}")
            out[col] = parsed

    # Validasi nominal (> 0)
    raw_amt = out.get("total_amount")
    if raw_amt is not None:
        try:
            angka = float(str(raw_amt).replace(".", "").replace(",", ""))
            if angka <= 0:
                warnings.append("total_amount harus > 0")
                out["total_amount"] = None
            else:
                out["total_amount"] = angka
        except ValueError:
            warnings.append(f"total_amount bukan angka: {raw_amt}")
            out["total_amount"] = None

    return out, warnings

def extract_invoice(teks: str) -> dict:
    if not teks or not teks.strip():
        return {"data": None, "mode": "error", "warnings": ["Input teks kosong."]}
    mentah = extract_with_regex(teks)
    gabung, mode = fill_missing_with_gemini(teks, mentah)
    valid, warnings = validate_invoice(gabung)
    return {"data": valid, "mode": mode, "warnings": warnings}