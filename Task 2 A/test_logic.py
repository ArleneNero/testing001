from logic import extract_invoice


def test_invoice_tanpa_due_date_return_null():
    teks = "Invoice Number: INV-01\nVendor: PT Tes\nInvoice Date: 2026-05-01\nTotal Amount: IDR 500000"
    res = extract_invoice(teks)
    assert res["data"]["invoice_number"] == "INV-01"
    assert res["data"]["due_date"] is None  # wajib honest null


def test_input_kosong_aman():
    res = extract_invoice("   ")
    assert res["data"] is None
    assert len(res["warnings"]) > 0


def test_fallback_saat_api_key_invalid(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "INVALID_KEY")
    teks = "TAGIHAN\nNo. Faktur: FAK-01\nDari: Toko Tes\nJumlah: Rp 100.000"
    res = extract_invoice(teks)
    assert res["mode"] == "regex_fallback_error"
    assert res["data"] is not None
