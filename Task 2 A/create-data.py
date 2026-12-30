import json
from pathlib import Path

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)

invoices = {
    "inv_01.txt": "INVOICE\nInvoice Number: INV-2026-001\nVendor: PT Awan Nusantara\nInvoice Date: 2026-05-01\nDue Date: 2026-05-15\nTotal Amount: IDR 1500000\n",
    "inv_02.txt": "INVOICE\nInvoice Number: INV-2026-002\nVendor: CV Karya Digital\nInvoice Date: 2026-05-03\nDue Date: 2026-05-18\nTotal Amount: IDR 2750000\n",
    "inv_03.txt": "INVOICE\nInvoice No: INV-2026-003\nVendor: Global Cloud Pte Ltd\nInvoice Date: 2026-05-05\nDue Date: 2026-05-20\nTotal: USD 450\n",
    "inv_04.txt": "INVOICE\nInvoice Number: INV-2026-004\nVendor: PT Logistik Cepat\nInvoice Date: 2026-05-07\nDue Date: 2026-05-21\nTotal Amount: IDR 820000\n",
    "inv_05.txt": "INVOICE\nInvoice No.: INV-2026-005\nVendor: Studio Desain Merdeka\nInvoice Date: 2026-05-09\nDue Date: 2026-05-24\nTotal Amount: SGD 320\n",
    # Tidak lengkap: tanpa Due Date (uji honest null)
    "inv_06.txt": "INVOICE\nInvoice Number: INV-2026-006\nVendor: CV Sinar Kertas\nInvoice Date: 2026-05-10\nTotal Amount: IDR 550000\n",
    # Format inkonsisten (DD/MM/YYYY & Rp) + tanpa Vendor
    "inv_07.txt": "INVOICE\nInvoice No: INV-2026-007\nInvoice Date: 15/05/2026\nDue Date: 30/05/2026\nTotal: Rp 1.250.000\n",
    # Label tidak standar (sengaja buat failure analysis mode regex vs hybrid)
    "inv_08.txt": "TAGIHAN\nNo. Faktur: FAK-2026-008\nDari: Toko Maju Bersama\nTanggal: 20 Mei 2026\nJumlah yang harus dibayar: Rp 850.000\n",
}

expected = {
    "inv_01.txt": {"invoice_number": "INV-2026-001", "vendor_name": "PT Awan Nusantara", "invoice_date": "2026-05-01", "due_date": "2026-05-15", "total_amount": 1500000.0, "currency": "IDR"},
    "inv_02.txt": {"invoice_number": "INV-2026-002", "vendor_name": "CV Karya Digital", "invoice_date": "2026-05-03", "due_date": "2026-05-18", "total_amount": 2750000.0, "currency": "IDR"},
    "inv_03.txt": {"invoice_number": "INV-2026-003", "vendor_name": "Global Cloud Pte Ltd", "invoice_date": "2026-05-05", "due_date": "2026-05-20", "total_amount": 450.0, "currency": "USD"},
    "inv_04.txt": {"invoice_number": "INV-2026-004", "vendor_name": "PT Logistik Cepat", "invoice_date": "2026-05-07", "due_date": "2026-05-21", "total_amount": 820000.0, "currency": "IDR"},
    "inv_05.txt": {"invoice_number": "INV-2026-005", "vendor_name": "Studio Desain Merdeka", "invoice_date": "2026-05-09", "due_date": "2026-05-24", "total_amount": 320.0, "currency": "SGD"},
    "inv_06.txt": {"invoice_number": "INV-2026-006", "vendor_name": "CV Sinar Kertas", "invoice_date": "2026-05-10", "due_date": None, "total_amount": 550000.0, "currency": "IDR"},
    "inv_07.txt": {"invoice_number": "INV-2026-007", "vendor_name": None, "invoice_date": "2026-05-15", "due_date": "2026-05-30", "total_amount": 1250000.0, "currency": "IDR"},
    "inv_08.txt": {"invoice_number": "FAK-2026-008", "vendor_name": "Toko Maju Bersama", "invoice_date": "2026-05-20", "due_date": None, "total_amount": 850000.0, "currency": "IDR"},
}

for nama, isi in invoices.items():
    (data_dir / nama).write_text(isi, encoding="utf-8")

(data_dir / "expected.json").write_text(json.dumps(expected, indent=2), encoding="utf-8")
print("Selesai! 8 invoice + expected.json tersimpan di folder data/")