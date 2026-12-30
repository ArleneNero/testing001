# Task 2 Option A — Document Intelligence (Invoice Extractor)

Aplikasi sederhana untuk mengekstrak field terstruktur dari teks invoice sintetis menggunakan pendekatan **hybrid (regex terlebih dahulu + fallback Gemini API jika ada field kosong)** beserta validasi dan aturan *honest `null`*.

## Struktur Folder

- `app.py` — Antarmuka web sederhana (Streamlit). Hanya memanggil fungsi dari `logic.py`.
- `logic.py` — Logika inti: ekstraksi regex, fallback Gemini API, validasi tanggal/mata uang/nominal, dan aturan *honest `null`*.
- `test_logic.py` — Automated tests (`pytest`).
- `create-data.py` — Generator 8 invoice sintetis dan `data/expected.json`.
- `eval.py` — Evaluasi akurasi per field, *correct null rate*, mode pemrosesan per invoice, dan daftar field gagal.
- `data/` — 8 file invoice sintetis (`inv_01.txt`–`inv_08.txt`) + `expected.json`.
- `.env.example` — Contoh konfigurasi environment variable (tanpa API key asli).
- `.gitignore` — Mencegah `.env`, `__pycache__/`, dan `.pytest_cache/` ikut ter-commit.

## Field yang Diekstrak

6 field (minimal 5): `invoice_number`, `vendor_name`, `invoice_date`, `due_date`, `total_amount`, `currency`.

## Cara Setup & Menjalankan

1. Install dependensi:
   ```powershell
   pip install -r requirements.txt
   ```
2. (Opsional untuk mode hybrid) Salin `.env.example` menjadi `.env`, lalu isi `GEMINI_API_KEY` dan `GEMINI_MODEL`. Jika `.env` tidak diisi, aplikasi tetap berjalan normal di mode `regex_only`.
3. (Opsional) Generate ulang data sintetis:
   ```powershell
   python create-data.py
   ```
4. Jalankan antarmuka Streamlit:
   ```powershell
   python -m streamlit run app.py
   ```
5. Jalankan evaluasi:
   ```powershell
   python eval.py
   ```
6. Jalankan automated tests:
   ```powershell
   python -m pytest -v
   ```

> **Catatan keamanan:** Hanya data sintetis yang dikirim ke API eksternal. API key disimpan di `.env` (diabaikan oleh `.gitignore`), tidak pernah di-hardcode di kode.

## Hasil Evaluasi Aktual

| Mode | Ringkasan Mode | Field-level Accuracy | Correct Null Rate | Field Gagal |
|---|---|---:|---:|---|
| `regex_only` (tanpa `.env`) | 8 `regex_only` | **43/48 (89.6%)** | **3/3 (100.0%)** | 5 field di `inv_08.txt` (`invoice_number`, `vendor_name`, `invoice_date`, `total_amount`, `currency`) |
| `hybrid_gemini` (dengan `.env`) | 5 `regex_only`, 3 `hybrid_gemini` | **47/48 (97.9%)** | **3/3 (100.0%)** | 1 field di `inv_08.txt` (`invoice_date`: expected `2026-05-20`, got `None`) |

### Failure Analysis Singkat (`inv_08.txt`)

- Pada mode `regex_only`, `inv_08.txt` gagal di 5 field karena labelnya memakai Bahasa Indonesia tidak standar (`TAGIHAN`, `No. Faktur`, `Dari`, `Tanggal`, `Jumlah yang harus dibayar`).
- Pada mode `hybrid_gemini`, 4 dari 5 field berhasil ditemukan oleh Gemini dan `due_date` tetap jujur bernilai `null`. Satu field yang masih gagal adalah `invoice_date` (`"Tanggal: 20 Mei 2026"`) karena `_parse_tanggal()` hanya mendukung format `%Y-%m-%d`, `%d/%m/%Y`, dan `%d-%m-%Y`, serta prompt Gemini belum secara eksplisit meminta normalisasi tanggal ke format `YYYY-MM-DD`.

## Hasil Automated Tests

`python -m pytest -v` → **3 passed in 32.47s** (`test_invoice_tanpa_due_date_return_null`, `test_input_kosong_aman`, `test_fallback_saat_api_key_invalid`).

## Limitasi yang Diketahui

1. Hanya mendukung input teks polos (belum ada OCR untuk PDF scan atau gambar).
2. Parsing tanggal di `_parse_tanggal()` belum mendukung nama bulan teks Bahasa Indonesia/Inggris (contoh: `20 Mei 2026`), dan prompt Gemini belum memaksa format ISO `YYYY-MM-DD`.
3. Parsing nominal di `validate_invoice()` menghapus semua `.` dan `,`, sehingga angka desimal seperti `USD 450.50` berisiko berubah menjadi `45050.0`.
4. Validasi belum memeriksa aturan rentang seperti `due_date >= invoice_date` dan masih berupa fungsi Python manual (belum memakai skema ketat seperti Pydantic).
5. Saat `.env` aktif, `test_invoice_tanpa_due_date_return_null` ikut memanggil Gemini API sehingga durasi `pytest` lebih lama dibanding mode offline.
