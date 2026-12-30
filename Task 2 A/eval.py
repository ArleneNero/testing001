import json
from pathlib import Path
from logic import extract_invoice

data_dir = Path(__file__).parent / "data"
expected = json.loads((data_dir / "expected.json").read_text(encoding="utf-8"))

total_field, benar_field = 0, 0
total_null, benar_null = 0, 0
gagal = []
modes = {}

for nama_file, kunci in expected.items():
    teks = (data_dir / nama_file).read_text(encoding="utf-8")
    hasil = extract_invoice(teks)
    pred = hasil["data"]
    mode = hasil["mode"]
    modes[mode] = modes.get(mode, 0) + 1

    print(f"[{nama_file}] mode={mode}")

    for field, target in kunci.items():
        total_field += 1
        val = pred.get(field)
        if val == target:
            benar_field += 1
        else:
            gagal.append((nama_file, field, target, val, mode))

        if target is None:
            total_null += 1
            if val is None:
                benar_null += 1

print(f"\nRingkasan Mode       : {modes}")
print(f"Field-level Accuracy : {benar_field}/{total_field} ({benar_field/total_field*100:.1f}%)")
print(f"Correct Null Rate    : {benar_null}/{total_null} ({benar_null/total_null*100:.1f}%)")
print("\nDaftar Field Gagal (buat Failure Analysis):")
if not gagal:
    print("- Tidak ada field gagal.")
for item in gagal:
    print(f"- {item[0]} ({item[4]}) | {item[1]}: expected={item[2]} -> got={item[3]}")