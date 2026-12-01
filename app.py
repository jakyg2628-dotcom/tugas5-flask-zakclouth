
"""
Pengembangan Tugas Individu 7 - Forms di Flask
Studi kasus: ZakClouth
"""

import re

from flask import (
    Flask, abort, redirect, render_template,
    request, url_for, flash
)

from forms import PemesananForm, ProdukForm

app = Flask(__name__)
app.config["SECRET_KEY"] = "zakclouth-kunci-rahasia-form-2026"

# ---------------------------------------------------------------------------
# Data (dictionary / list sebagai pengganti database)
# ---------------------------------------------------------------------------
NAMA_TOKO = "ZakClouth"
MIN_PANJANG = 4

PENGGUNA = {
    "zakysai": {
        "nama": "M Zaky Sai",
        "email": "zakysai@mail.com",
        "member": True,
        "hobi": ["Coding", "Desain", "Fashion"]
    },
    "andi": {
        "nama": "Andi Pratama",
        "email": "andi@mail.com",
        "member": False,
        "hobi": ["Futsal", "Musik"]
    },
    "citra": {
        "nama": "Citra Lestari",
        "email": "citra@mail.com",
        "member": True,
        "hobi": []
    },
}

PRODUK = [
    {
        "id": 1, "nama": "Kaos Oversize Cloud",
        "kategori": "kaos", "harga": 89000,
        "stok": 25,
        "deskripsi": "Kaos oversize katun combed 24s, nyaman dipakai seharian."
    },
    {
        "id": 2, "nama": "Hoodie ZakClouth",
        "kategori": "hoodie", "harga": 185000,
        "stok": 3,
        "deskripsi": "Hoodie fleece tebal dengan sablon logo ZakClouth di dada."
    },
    {
        "id": 3, "nama": "Kemeja Flannel",
        "kategori": "kemeja", "harga": 150000,
        "stok": 0,
        "deskripsi": "Kemeja flannel motif kotak, cocok untuk gaya kasual."
    },
    {
        "id": 4, "nama": "Celana Cargo",
        "kategori": "celana", "harga": 175000,
        "stok": 12,
        "deskripsi": "Celana cargo 6 saku dengan bahan twill yang kuat."
    },
]

PESANAN = []


# ---------------------------------------------------------------------------
# Fungsi bantu & filter kustom
# ---------------------------------------------------------------------------
@app.template_filter("rupiah")
def format_rupiah(nilai):
    """18000 -> Rp18.000"""
    return "Rp" + f"{nilai:,}".replace(",", ".")


@app.context_processor
def data_global():
    return {"nama_toko": NAMA_TOKO}


def periksa_username(username):
    if len(username) < MIN_PANJANG:
        return False, False, f"Username minimal {MIN_PANJANG} karakter."

    if not re.fullmatch(r"[a-z0-9_]+", username):
        return False, False, "Hanya boleh huruf, angka, dan garis bawah (_)."

    return True, username not in PENGGUNA, ""


# ---------------------------------------------------------------------------
# Route statis
# ---------------------------------------------------------------------------
@app.route("/beranda")
@app.route("/")
def index():
    terlaris = [p for p in PRODUK if p["stok"] > 0][:3]
    return render_template("index.html", terlaris=terlaris)


@app.route("/tentang")
def tentang():
    return render_template("tentang.html")


@app.route("/produk")
def produk():
    kata = request.args.get("q", "").strip()
    hasil = [p for p in PRODUK if kata.lower() in p["nama"].lower()]
    return render_template("produk.html", produk=hasil, kata=kata)


@app.route("/kontak")
def kontak():
    return render_template("kontak.html")


# ---------------------------------------------------------------------------
# Detail produk
# ---------------------------------------------------------------------------
@app.route("/produk/<int:id>")
def detail_produk(id):
    item = next((p for p in PRODUK if p["id"] == id), None)

    if item is None:
        abort(404)

    return render_template("produk_detail.html", p=item)


# ---------------------------------------------------------------------------
# Cek username
# ---------------------------------------------------------------------------
@app.route("/cek")
@app.route("/cek/<username>")
def cek_username(username=None):
    if username is None:
        username = request.args.get("u", "")

    username = username.strip().lower()

    if username == "":
        return render_template("cek.html", username="", dicek=False)

    valid, tersedia, alasan = periksa_username(username)
    status = 200 if valid else 400

    return render_template(
        "cek.html",
        username=username,
        dicek=True,
        valid=valid,
        tersedia=tersedia,
        alasan=alasan
    ), status


@app.route("/user/<username>")
def profil_user(username):
    username = username.strip().lower()

    if len(username) < MIN_PANJANG:
        return redirect(url_for("cek_username", username=username))

    data = PENGGUNA.get(username)

    if data is None:
        abort(404)

    return render_template("user.html", username=username, u=data)


@app.route("/daftar-user")
def daftar_user():
    return render_template("daftar_user.html", pengguna=PENGGUNA)


# ---------------------------------------------------------------------------
# FORM 1: Pemesanan produk
# ---------------------------------------------------------------------------
@app.route("/pemesanan", methods=["GET", "POST"])
def pemesanan():
    form = PemesananForm()

    # Menyesuaikan pilihan produk dengan produk yang tersedia di toko
    form.produk.choices = [
        ("", "Pilih Produk")
    ] + [
        (str(p["id"]), p["nama"])
        for p in PRODUK if p["stok"] > 0
    ]

    if form.validate_on_submit():
        id_produk = int(form.produk.data)
        item = next((p for p in PRODUK if p["id"] == id_produk), None)

        if item is None:
            flash("Produk tidak ditemukan.", "danger")
            return render_template("pemesanan.html", form=form)

        if form.jumlah.data > item["stok"]:
            flash("Jumlah pesanan melebihi stok yang tersedia.", "danger")
            return render_template("pemesanan.html", form=form)

        pesanan_baru = {
            "nama": form.nama.data,
            "email": form.email.data,
            "produk": item["nama"],
            "jumlah": form.jumlah.data,
            "alamat": form.alamat.data
        }

        PESANAN.append(pesanan_baru)
        item["stok"] -= form.jumlah.data

        flash("Pesanan berhasil dikirim!", "success")
        return redirect(url_for("pemesanan"))

    return render_template("pemesanan.html", form=form)


# ---------------------------------------------------------------------------
# FORM 2: Tambah produk (dashboard admin sederhana)
# ---------------------------------------------------------------------------
@app.route("/admin/tambah-produk", methods=["GET", "POST"])
def tambah_produk():
    form = ProdukForm()

    if form.validate_on_submit():
        produk_baru = {
            "id": max((p["id"] for p in PRODUK), default=0) + 1,
            "nama": form.nama.data,
            "kategori": form.kategori.data,
            "harga": form.harga.data,
            "stok": form.stok.data,
            "deskripsi": form.deskripsi.data
        }

        PRODUK.append(produk_baru)

        flash("Produk berhasil ditambahkan!", "success")
        return redirect(url_for("tambah_produk"))

    return render_template("tambah_produk.html", form=form)


# ---------------------------------------------------------------------------
# Redirect URL lama
# ---------------------------------------------------------------------------
@app.route("/home")
def home_lama():
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Custom halaman error
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def tidak_ditemukan(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
