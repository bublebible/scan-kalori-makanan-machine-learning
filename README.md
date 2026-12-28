# Scan Makanan Kalori — Versi Python + CSV

## Struktur
- `app.py` — backend Python (Flask): membaca dataset CSV, menghitung gizi, menghitung target diet.
- `dataset-makanan.csv` — dataset gizi 71 makanan (nilai per 100 gram).
- `templates/index.html` — tampilan web.
- `requirements.txt` — daftar library Python.
- `Training_Scan_Makanan_Notebook.ipynb` — notebook training model Machine Learning dari dataset makanan.
- `MULAI-scan-makanan.bat` — berkas bantuan menjalankan aplikasi di Windows.

## Cara menjalankan
```bash
pip install -r requirements.txt
python app.py
```
Lalu buka http://127.0.0.1:5000 di browser.

## Alur kerja
1. Pengguna upload foto makanan (pratinjau tampil di web).
2. Pengguna memilih nama makanan dari daftar yang dibaca backend dari `dataset-makanan.csv`.
3. Backend Python menghitung kalori, protein, lemak, karbohidrat, dan serat sesuai berat porsi.
4. Bagian Target Diet menerima BB, TB, umur, jenis kelamin, aktivitas, target BB, dan durasi bulan, lalu backend menghitung IMT, BMR, TDEE, dan target kalori harian.
5. Backend menyusun saran menu sehari dari dataset CSV mendekati target kalori itu (sarapan 25%, makan siang 35%, camilan 10%, makan malam 30%), lengkap kalori, protein, lemak, karbohidrat, dan serat per makanan, per waktu makan, dan total sehari. Tombol Ganti Variasi Menu mengganti pilihan makanannya.

## Endpoint backend
- `GET /` — halaman web
- `GET /api/makanan` — semua data makanan dari CSV
- `POST /api/hitung` — hitung gizi berdasarkan nama makanan dan gram
- `POST /api/target-diet` — hitung target diet
- `POST /api/saran-menu` — saran menu sehari (sarapan, makan siang, camilan, makan malam) dari dataset CSV sesuai target kalori, lengkap nilai gizi per makanan dan total sehari; kirim `variasi` untuk ganti menu

## Catatan
Versi Python simple ini memakai pilihan nama makanan manual dari dataset CSV, bukan deteksi AI otomatis dari foto. Dataset CSV adalah dataset gizi, bukan data training model.

## Tampilan dashboard
Halaman utama dibuat seperti dashboard: sidebar menu, kartu ringkasan, panel scan/pilih makanan, panel target diet, kartu saran menu sehari, dan tabel dataset CSV yang bisa dicari.

## Launcher Windows
Di Windows, klik dua kali `MULAI-scan-makanan.bat` untuk mengecek Python, memasang Flask bila belum ada, menjalankan backend, dan membuka dashboard otomatis. Jendela hitam jangan ditutup selama demo; tekan Ctrl+C untuk berhenti.
