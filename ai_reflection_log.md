# AI Assistance & Learning Reflection Log

Catatan pribadi singkat dan faktual untuk bahan penyusunan PDF **AI Assistance & Learning Reflection** (maks. 1 halaman) sesuai panduan V-TEKI AI Engineer Intern Assessment 2027.

---

## Entri 1 — Audit Awal `Task 2 A/` (Document Intelligence)

- **Tanggal:** 2026-12-27
1. **Task / Folder:** Task 2 Option A (`Task 2 A/` — Document Intelligence)
2. **AI Tool yang Dipakai:** Antigravity IDE (Gemini)
3. **Bagian yang Dibantu AI:** Melakukan audit *read-only* terhadap kode (`app.py`, `logic.py`, `create-data.py`, `eval.py`, `data/expected.json`, `README.md`) dibandingkan dengan Common Requirements Task 2 dan Option A pada dokumen panduan V-TEKI. AI juga membantu menjalankan pengecekan `pytest`, `eval.py`, dan validasi ketersediaan model Gemini tanpa mengubah file apa pun.
4. **Kendala / Bug / Error Asli:**
   - Perintah `pytest` / `streamlit` tidak terbaca langsung di PowerShell (meski paket `pytest` dan `streamlit` sudah terpasang di environment Python 3.13 yang digunakan).
   - Menjalankan `python -m pytest -v` menghasilkan `collected 0 items` (`no tests ran in 0.03s`) karena 2 fungsi test masih berada di dalam `logic.py`, bukan di file berpola `test_*.py`.
   - Hasil `python eval.py` menunjukkan `Field-level Accuracy : 43/48 (89.6%)` dan `Correct Null Rate : 3/3 (100.0%)`, dengan 5 field gagal yang seluruhnya berasal dari `inv_08.txt` (`invoice_number`, `vendor_name`, `invoice_date`, `total_amount`, `currency` semuanya mengembalikan `None`).
   - Integrasi `.env` Gemini API belum aktif: `load_dotenv()` belum dipanggil di kode sehingga `os.getenv("GEMINI_API_KEY")` terbaca `None` dan proses selalu jatuh ke mode `regex_only`. Selain itu `GEMINI_MODEL` tidak dibaca (kode masih hardcode `model="gemini-2.5-flash"`), dan file `.gitignore` serta `.env.example` belum ada.
5. **Investigasi & Verifikasi Saya:**
   - Mengecek keberadaan modul Python (`python-dotenv`, `google.genai`, `streamlit`, `pydantic`) dengan `importlib.util.find_spec(...)` dan semuanya terpasang (`True`).
   - Menjalankan ulang test secara spesifik dengan `python -m pytest logic.py -v` untuk membuktikan 2 fungsi test di `logic.py` sebenarnya valid (`2 passed in 0.04s`).
   - Menjalankan `python eval.py` untuk melihat metrik aktual serta daftar field gagal di `inv_08.txt`.
   - Menguji fallback lokal secara *in-memory* tanpa mengubah file: tanpa `load_dotenv()` mengembalikan `mode: 'regex_only'`; dengan key invalid mengembalikan `mode: 'regex_fallback_error'` tanpa crash.
   - Mengecek ketersediaan model via `client.models.list()` (dengan `.env` dimuat sementara di memori) dan memastikan baik model yang tertulis di konfigurasi lokal maupun `gemini-2.5-flash` sama-sama tersedia/aktif. *(Nilai key/isi `.env` tidak dicatat di sini.)*
6. **Solusi Akhir:**
   - Status saat ini: masih tahap audit *read-only* (belum ada file kode yang diubah).
   - Command yang sudah terverifikasi berjalan saat ini:
     - `python -m pytest logic.py -v` → `2 passed in 0.04s`
     - `python eval.py` → `43/48 (89.6%)`, Correct Null Rate `3/3 (100.0%)` (mode `regex_only`)
   - Rencana perbaikan berikutnya (menunggu persetujuan sebelum edit): memanggil `load_dotenv()` & membaca `GEMINI_MODEL`, membuat `.gitignore` + `.env.example`, memindahkan 2 test ke `test_logic.py`, menampilkan `mode` di `eval.py`, serta mengisi `README.md` + `requirements.txt`.
7. **Konsep Baru / Rencana Perbaikan ke Depan:**
   - Memahami bahwa `pytest` secara default hanya mencari file `test_*.py` / `*_test.py` (sehingga test di dalam `logic.py` terlewat saat dijalankan tanpa argumen nama file), dan bahwa file `.env` tidak otomatis dibaca Python tanpa memanggil `load_dotenv()`.
   - Ke depan, jika waktu cukup: memperbaiki parsing nominal desimal pada `validate_invoice()` (agar format seperti `USD 450.50` tidak kehilangan titik desimal) serta menambahkan pengecekan `due_date >= invoice_date`.
8. **Estimasi Waktu Aktual:** *(Belum diisi — tambahkan durasi kerja aktual di sini)*

---

## Entri 2 — Perbaikan `Task 2 A/` (`.env`, `test_logic.py`, `eval.py`, `README.md`)

- **Tanggal:** 2026-12-27
1. **Task / Folder:** Task 2 Option A (`Task 2 A/` — Document Intelligence)
2. **AI Tool yang Dipakai:** Antigravity IDE (Gemini)
3. **Bagian yang Dibantu AI:** Mengaktifkan pemuatan `.env` dan `GEMINI_MODEL` di `logic.py`, memindahkan test ke `test_logic.py` (+ menambah 1 test fallback key invalid), menambahkan log `mode` di `eval.py`, membuat `.gitignore`, `.env.example`, `requirements.txt`, serta menulis `README.md`.
4. **Kendala / Bug / Error Asli:**
   - Sebelum perbaikan, `python -m pytest -v` menemukan `0 items` dan `eval.py` hanya jalan di `regex_only` (`43/48 = 89.6%`).
   - Setelah mode hybrid aktif, 1 field di `inv_08.txt` masih gagal: `inv_08.txt (hybrid_gemini) | invoice_date: expected=2026-05-20 -> got=None`.
   - `python -m pytest -v` selesai dalam `32.47s` karena `test_invoice_tanpa_due_date_return_null` masih memicu panggilan API Gemini saat `.env` aktif.
5. **Investigasi & Verifikasi Saya:**
   - Menjalankan `python -m pytest -v` dan `python eval.py` setelah perbaikan untuk memverifikasi hasil nyata di kedua mode.
   - Memastikan file `.env` tidak pernah dimasukkan ke `.env.example`, `README.md`, maupun log ini, dan sudah didaftarkan di `.gitignore`.
6. **Solusi Akhir:**
   - `logic.py` memanggil `load_dotenv(Path(__file__).parent / ".env")` dan membaca `os.getenv("GEMINI_MODEL", "gemini-2.5-flash")`.
   - `python -m pytest -v` → `3 passed in 32.47s`.
   - `python eval.py` (mode hybrid) → `Ringkasan Mode: {'regex_only': 5, 'hybrid_gemini': 3}`, `Field-level Accuracy: 47/48 (97.9%)`, `Correct Null Rate: 3/3 (100.0%)`, 1 field gagal (`inv_08.txt | invoice_date`).
   - `README.md`, `.gitignore`, `.env.example`, dan `requirements.txt` selesai dibuat.
7. **Konsep Baru / Rencana Perbaikan ke Depan:**
   - Menemukan contoh nyata *failure analysis* hybrid: LLM membantu membaca label Bahasa Indonesia, tetapi validasi lokal (`_parse_tanggal`) tetap bisa menolak output jika format tanggal belum diseragamkan ke `YYYY-MM-DD`.
   - Rencana peningkatan sederhana berikutnya: mengisolasi unit test dari API dengan `monkeypatch.delenv("GEMINI_API_KEY", raising=False)` agar `pytest` selalu cepat/offline, serta memperbaiki prompt/format tanggal untuk `20 Mei 2026` dan parsing nominal desimal.
8. **Estimasi Waktu Aktual:** *(Belum diisi — tambahkan durasi kerja aktual di sini)*

---

## Entri 3 — Justifikasi Pendekatan Hybrid (`Task 2 A/`)

- **Tanggal:** 2026-12-27
1. **Task / Folder:** Task 2 Option A (`Task 2 A/` — Document Intelligence)
2. **AI Tool yang Dipakai:** Antigravity IDE (Gemini)
3. **Bagian yang Dibantu AI:** Membantu menjelaskan ulang tujuan asli Task 2A di panduan V-TEKI serta alasan teknis memilih pendekatan hybrid (regex dulu + fallback Gemini hanya jika ada field kosong) dibanding full LLM atau full regex.
4. **Kendala / Bug / Error Asli:** Sempat bingung apakah Task 2A wajib memakai API key LLM dan apakah pemanggilan Gemini hanya di `inv_06`–`inv_08` bersifat *hardcoded*.
5. **Investigasi & Verifikasi Saya:** Mengecek langsung logika di `logic.py` (`kosong = [k for k, v in hasil_regex.items() if v is None]`) dan memastikan penentuan mode murni dinamis berdasarkan field `None`, bukan nama file.
6. **Solusi Akhir:** Mempertahankan arsitektur **hybrid** dengan justifikasi berikut:
   - **Hemat biaya & kuota:** Pola standar yang sudah tertangkap regex tidak perlu memanggil API Gemini.
   - **Lebih cepat & deterministik:** Regex berjalan dalam milidetik dan hasilnya selalu konsisten untuk format baku.
   - **Fleksibel untuk format tak standar:** Gemini hanya aktif secara dinamis ketika ada field `None` (misalnya `inv_08.txt` yang memakai label Bahasa Indonesia seperti `No. Faktur` dan `Dari`), serta tetap melakukan *double check* pada invoice yang memang tidak memiliki field tertentu (`inv_06.txt`, `inv_07.txt`).
   - **Aman tanpa API key:** Jika `.env` kosong atau API error, aplikasi tetap berjalan normal di mode `regex_only` / `regex_fallback_error` sesuai syarat panduan V-TEKI.
7. **Konsep Baru / Rencana Perbaikan ke Depan:** Memahami bahwa *deterministic extraction* (regex) sangat layak dipakai sebagai lapisan utama, dan LLM paling efektif dipakai sebagai *fallback* terukur untuk kasus ambigu/non-standar — bukan menggantikan semua logika yang sudah bisa diselesaikan dengan aturan sederhana.
8. **Estimasi Waktu Aktual:** *(Belum diisi — tambahkan durasi kerja aktual di sini)*
