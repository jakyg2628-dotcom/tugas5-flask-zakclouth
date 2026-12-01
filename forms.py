
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    EmailField,
    SelectField,
    IntegerField,
    TextAreaField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    NumberRange
)


class PemesananForm(FlaskForm):
    nama = StringField("Nama", validators=[
        DataRequired(message="Nama wajib diisi"),
        Length(min=3, max=50, message="Nama harus 3-50 karakter")
    ])

    email = EmailField("Email", validators=[
        DataRequired(message="Email wajib diisi"),
        Email(message="Format email tidak valid")
    ])

    produk = SelectField("Produk", choices=[
        ("", "Pilih Produk"),
        ("Kaos", "Kaos"),
        ("Hoodie", "Hoodie"),
        ("Jaket", "Jaket")
    ], validators=[
        DataRequired(message="Silakan pilih produk")
    ])

    jumlah = IntegerField("Jumlah", validators=[
        DataRequired(message="Jumlah wajib diisi"),
        NumberRange(min=1, message="Jumlah minimal 1")
    ])

    alamat = TextAreaField("Alamat Pengiriman", validators=[
        DataRequired(message="Alamat wajib diisi"),
        Length(min=10, message="Alamat minimal 10 karakter")
    ])

    submit = SubmitField("Pesan Sekarang")


class ProdukForm(FlaskForm):
    nama = StringField("Nama Produk", validators=[
        DataRequired(message="Nama produk wajib diisi"),
        Length(min=3, max=50, message="Nama harus 3-50 karakter")
    ])

    
    kategori = SelectField("Kategori", choices=[
        ("", "Pilih Kategori"),
        ("kaos", "Kaos"),
        ("hoodie", "Hoodie"),
        ("kemeja", "Kemeja"),
        ("celana", "Celana")
    ], validators=[
        DataRequired(message="Kategori wajib dipilih")
    ])


    harga = IntegerField("Harga", validators=[
        DataRequired(message="Harga wajib diisi"),
        NumberRange(min=1, message="Harga harus lebih dari 0")
    ])

    stok = IntegerField("Stok", validators=[
        DataRequired(message="Stok wajib diisi"),
        NumberRange(min=0, message="Stok tidak boleh negatif")
    ])

    deskripsi = TextAreaField("Deskripsi", validators=[
        DataRequired(message="Deskripsi wajib diisi"),
        Length(min=5, message="Deskripsi minimal 5 karakter")
    ])

    submit = SubmitField("Tambah Produk")
