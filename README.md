# Weather Analytics Dashboard

Dashboard web untuk menganalisis data cuaca harian (suhu dan curah hujan). Data diambil dari **Open-Meteo API**, disimpan ke database **SQL**, dianalisis dengan **pandas**, lalu ditampilkan sebagai ringkasan statistik dan grafik interaktif.

Proyek ini saya buat untuk belajar Python dan Django, serta membuktikan alur kerja data dari ujung ke ujung: **API → database → analisis → visualisasi**.

![Tampilan dashboard](<img width="953" height="476" alt="image" src="https://github.com/user-attachments/assets/713ed8f2-4381-43c4-bf10-3c445fe871e1" />
)

## Fitur

- Mengambil data cuaca historis dari REST API pihak ketiga (Open-Meteo), tanpa API key.
- Menyimpan data ke database lewat Django ORM. Data tidak ganda, karena ada unique constraint pada kombinasi kota dan tanggal.
- Memilih kota lewat dropdown, dan memperbarui data dengan tombol **Refresh Data**.
- Menghitung statistik dengan pandas:
  - rata-rata suhu dan rata-rata curah hujan
  - jumlah hari hujan
  - hari terpanas dan hari terbasah
  - korelasi Pearson antara suhu dan curah hujan
  - rolling average 7 hari untuk suhu
- Grafik suhu harian dan rata-rata bergerak 7 hari (Chart.js).
- Endpoint JSON untuk hasil analisis.
- Perintah CLI `fetch_weather` untuk mengisi database dari terminal.

## Alur Kerja

```
Open-Meteo API  ──►  services.py  ──►  Database (SQL)  ──►  analysis.py (pandas)  ──►  Dashboard + JSON
  (requests)        (update_or_create)      (Django ORM)       (DataFrame, rolling,        (template + Chart.js)
                                                                 korelasi)
```

## Teknologi

| Bagian | Teknologi |
|---|---|
| Bahasa | Python 3 |
| Framework | Django |
| Database | SQLite (bisa diganti MySQL/PostgreSQL lewat `settings.py`) |
| HTTP client | requests |
| Analisis data | pandas |
| Frontend | Django Template, Chart.js |
| Sumber data | Open-Meteo Archive API |

## Struktur Proyek

```
config/                     # pengaturan project (settings, urls)
weather/
├── models.py               # City dan WeatherRecord
├── services.py             # ambil data dari API lalu simpan ke database
├── analysis.py             # analisis data dengan pandas
├── views.py                # dashboard, refresh, endpoint JSON
├── urls.py                 # routing
├── templates/weather/      # tampilan dashboard
├── management/commands/
│   └── fetch_weather.py    # perintah CLI untuk mengambil data
└── tests.py                # tes otomatis
```

## Desain Database

**City**

| Kolom | Tipe | Keterangan |
|---|---|---|
| id | integer | primary key |
| name | varchar(100) | unik |
| latitude | float | |
| longitude | float | |

**WeatherRecord**

| Kolom | Tipe | Keterangan |
|---|---|---|
| id | integer | primary key |
| city | foreign key | relasi ke City (`on_delete=CASCADE`) |
| date | date | |
| temp_mean, temp_max, temp_min | float (nullable) | suhu harian (°C) |
| precipitation | float (nullable) | curah hujan (mm) |

Constraint: `UNIQUE (city, date)` agar tidak ada data ganda saat data diambil berulang.

## Cara Menjalankan

```bash
# 1. Clone dan masuk ke folder proyek
git clone https://github.com/limzi08/<nama-repo>.git
cd <nama-repo>

# 2. Buat virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependensi
pip install -r requirements.txt

# 4. Buat tabel database
python manage.py migrate

# 5. Ambil data dari API
python manage.py fetch_weather

# 6. Jalankan server
python manage.py runserver
```

Buka `http://127.0.0.1:8000`.

Untuk menjalankan tes:

```bash
python manage.py test
```

## Endpoint

Kota dipilih lewat parameter `city_id`.

| Method | URL | Fungsi |
|---|---|---|
| GET | `/?city_id=<id>` | Halaman dashboard untuk kota terpilih |
| POST | `/refresh/` | Mengambil ulang data kota dari API |
| GET | `/api/analysis/?city_id=<id>` | Hasil analisis dalam format JSON |

Route didaftarkan dengan `app_name = "weather"`, jadi di template dipanggil dengan namespace, misalnya `{% url 'weather:refresh' %}`.

## Yang Saya Pelajari

**Python dan Django**
- Struktur project dan app Django, serta perbedaan keduanya.
- Membuat model, lalu menjalankan `makemigrations` dan `migrate` untuk membentuk tabel.
- Relasi `ForeignKey`, `related_name`, dan `UniqueConstraint`.
- Routing (`urls.py`), view berbasis fungsi, dan template Django.
- Membuat custom management command.
- Menulis tes otomatis dengan `unittest.mock` agar tes tidak bergantung pada internet.

**API**
- Memanggil REST API dengan `requests`, mengirim parameter, dan membaca respons JSON.
- Menangani error jaringan dengan `raise_for_status()` dan `try/except`.
- Membuat endpoint JSON sendiri.

**SQL dan ORM**
- Query lewat Django ORM (`filter`, `values`, `update_or_create`).
- Mencegah data ganda dengan constraint di level database.
- Membuat operasi simpan yang aman dijalankan berulang (idempotent).

**Analisis data**
- Mengubah queryset menjadi DataFrame pandas.
- Membersihkan data kosong, `groupby`, dan `agg`.
- Rolling average dan korelasi Pearson, serta cara membaca hasilnya.

**Praktik baik**
- Memisahkan logika ke `services.py` dan `analysis.py`, bukan menumpuknya di view.
- Memakai virtual environment dan `requirements.txt`.
- Menjaga keamanan form dengan CSRF token, dan hanya menerima POST untuk aksi yang mengubah data.

## Rencana Pengembangan

- [ ] Memakai MySQL atau PostgreSQL.
- [ ] Menambah variabel lain (kecepatan angin, kelembapan).
- [ ] Filter rentang tanggal di dashboard.
- [ ] Membandingkan beberapa kota dalam satu grafik.
- [ ] Menjadwalkan pengambilan data otomatis (cron atau Celery).
- [ ] Deploy ke server publik.

## Sumber Data

Data cuaca disediakan oleh [Open-Meteo](https://open-meteo.com/) (Historical Weather API).

## Penulis

**Alim Afandi** · [GitHub](https://github.com/limzi08) · [LinkedIn](https://www.linkedin.com/in/alim-afandi-2a54ab371/)
