from flask import Flask, render_template, request, jsonify
import csv
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "dataset-makanan.csv")


def baca_dataset():
    """Baca dataset gizi makanan dari file CSV."""
    makanan = []
    with open(DATASET_PATH, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            makanan.append({
                "nama": row["nama_makanan"],
                "kategori": row["kategori"],
                "kalori": float(row["kalori_kkal_per_100g"]),
                "protein": float(row["protein_g_per_100g"]),
                "lemak": float(row["lemak_g_per_100g"]),
                "karbohidrat": float(row["karbohidrat_g_per_100g"]),
                "serat": float(row["serat_g_per_100g"]),
                "porsi_g": float(row["porsi_umum_g"]),
                "label_porsi": row["label_porsi"],
            })
    return makanan


@app.route("/")
def index():
    return render_template("index.html", makanan=baca_dataset())


@app.route("/api/makanan")
def api_makanan():
    """Endpoint dataset: semua makanan dari CSV dalam format JSON."""
    return jsonify(baca_dataset())


@app.route("/api/hitung", methods=["POST"])
def api_hitung():
    """Hitung nilai gizi makanan berdasarkan berat porsi (gram)."""
    data = request.get_json()
    nama = data.get("nama")
    gram = float(data.get("gram", 100))

    for makanan in baca_dataset():
        if makanan["nama"] == nama:
            faktor = gram / 100
            return jsonify({
                "nama": nama,
                "gram": gram,
                "kalori": round(makanan["kalori"] * faktor, 1),
                "protein": round(makanan["protein"] * faktor, 1),
                "lemak": round(makanan["lemak"] * faktor, 1),
                "karbohidrat": round(makanan["karbohidrat"] * faktor, 1),
                "serat": round(makanan["serat"] * faktor, 1),
            })
    return jsonify({"error": "Makanan tidak ditemukan di dataset"}), 404


@app.route("/api/target-diet", methods=["POST"])
def api_target_diet():
    """Hitung IMT, BMR, TDEE, dan target kalori diet per hari."""
    data = request.get_json()
    bb = float(data["bb"])              # berat badan sekarang (kg)
    tb = float(data["tb"])              # tinggi badan (cm)
    umur = int(data["umur"])
    jenis_kelamin = data["jenis_kelamin"]   # "laki-laki" / "perempuan"
    aktivitas = float(data["aktivitas"])    # 1.2 ringan, 1.375 sedang, 1.55 aktif
    target_bb = float(data["target_bb"])    # target berat badan (kg)
    bulan = float(data["bulan"])            # durasi diet (bulan)

    tinggi_m = tb / 100
    imt = bb / (tinggi_m ** 2)

    # Rumus Mifflin-St Jeor
    if jenis_kelamin == "laki-laki":
        bmr = 10 * bb + 6.25 * tb - 5 * umur + 5
    else:
        bmr = 10 * bb + 6.25 * tb - 5 * umur - 161

    tdee = bmr * aktivitas

    # 1 kg lemak tubuh kira-kira 7700 kkal
    selisih_kg = bb - target_bb
    defisit_per_hari = selisih_kg * 7700 / (bulan * 30)
    target_kalori = tdee - defisit_per_hari

    # Batas aman: defisit maksimal 1000 kkal/hari, kalori minimal 1200 kkal/hari
    peringatan = None
    if defisit_per_hari > 1000:
        target_kalori = tdee - 1000
        peringatan = "Target terlalu cepat, defisit dibatasi maksimal 1000 kkal/hari."
    if target_kalori < 1200:
        target_kalori = 1200
        peringatan = "Target kalori dibatasi minimal 1200 kkal/hari agar aman."

    return jsonify({
        "imt": round(imt, 1),
        "bmr": round(bmr),
        "tdee": round(tdee),
        "target_kalori_per_hari": round(target_kalori),
        "protein_g": round(target_kalori * 0.30 / 4),
        "karbohidrat_g": round(target_kalori * 0.40 / 4),
        "lemak_g": round(target_kalori * 0.30 / 9),
        "serat_g": 30,
        "peringatan": peringatan,
    })


def _pilih(makanan, kategori, indeks):
    pilihan = [m for m in makanan if m["kategori"] == kategori]
    return pilihan[indeks % len(pilihan)]


def _item(makanan_item, gram):
    faktor = gram / 100
    return {
        "nama": makanan_item["nama"],
        "gram": gram,
        "kalori": round(makanan_item["kalori"] * faktor, 1),
        "protein": round(makanan_item["protein"] * faktor, 1),
        "lemak": round(makanan_item["lemak"] * faktor, 1),
        "karbohidrat": round(makanan_item["karbohidrat"] * faktor, 1),
        "serat": round(makanan_item["serat"] * faktor, 1),
    }


def _susun_menu(makanan, target_kalori, variasi):
    """Susun saran menu sehari dari dataset CSV mendekati target kalori."""
    # Pembagian kalori: sarapan 25%, makan siang 35%, camilan 10%, makan malam 30%
    rencana = [
        ("Sarapan", 0.25, [("Pokok & Mie", variasi), ("Lauk", variasi + 1), ("Buah", variasi)]),
        ("Makan Siang", 0.35, [("Pokok & Mie", variasi + 2), ("Lauk", variasi + 3), ("Sayur & Kuah", variasi)]),
        ("Camilan", 0.10, [("Buah", variasi + 3)]),
        ("Makan Malam", 0.30, [("Pokok & Mie", variasi + 4), ("Lauk", variasi + 5), ("Sayur & Kuah", variasi + 2)]),
    ]
    hasil = []
    total = {"kalori": 0, "protein": 0, "lemak": 0, "karbohidrat": 0, "serat": 0}
    for nama_waktu, porsi_kalori, daftar in rencana:
        target_waktu = target_kalori * porsi_kalori
        bahan = [_pilih(makanan, kategori, indeks) for kategori, indeks in daftar]
        # Kalori satu porsi umum tiap bahan, lalu skalakan gramnya bersama-sama
        kalori_porsi = sum(b["kalori"] * b["porsi_g"] / 100 for b in bahan)
        skala = target_waktu / kalori_porsi if kalori_porsi else 1
        items = []
        for b in bahan:
            gram = max(30, round(b["porsi_g"] * skala / 5) * 5)
            items.append(_item(b, gram))
        subtotal = {k: round(sum(i[k] for i in items), 1) for k in total}
        for k in total:
            total[k] = round(total[k] + subtotal[k], 1)
        hasil.append({"waktu": nama_waktu, "items": items, "subtotal": subtotal})
    return {"target_kalori": round(target_kalori), "menu": hasil, "total_sehari": total}


@app.route("/api/saran-menu", methods=["POST"])
def api_saran_menu():
    """Saran olahan/menu sehari dari dataset CSV sesuai target kalori."""
    data = request.get_json() or {}
    target_kalori = float(data.get("target_kalori", 1800))
    variasi = int(data.get("variasi", 0))
    return jsonify(_susun_menu(baca_dataset(), target_kalori, variasi))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
