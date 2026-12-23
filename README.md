# TUBES_PBO_Siddiq

NAMA : Ahmad Siddiq Albasri
NIM: 202512045

# 🦋 MORPHIA
### Aplikasi Desktop Manajemen Proyek dan Kolaborasi Tim

**MORPHIA** merupakan aplikasi desktop berbasis Python yang dikembangkan untuk membantu pengelolaan proyek, pembagian tugas, komunikasi, serta kolaborasi antaranggota tim dalam satu platform terintegrasi.

MORPHIA dirancang dengan tampilan modern yang mengusung identitas visual kupu-kupu dengan perpaduan warna ungu, navy, dan cyan. Aplikasi ini juga menyediakan pilihan tema terang dan gelap untuk memberikan pengalaman penggunaan yang nyaman.

**Organize. Collaborate. Transform.**

---

## 📌 Tentang Aplikasi

Dalam kegiatan pengelolaan proyek, diperlukan sistem yang dapat membantu pengguna mengatur pekerjaan, memantau perkembangan tugas, mengelola anggota tim, dan melakukan komunikasi secara terstruktur.

MORPHIA hadir sebagai solusi berbasis desktop yang menggabungkan berbagai kebutuhan tersebut ke dalam satu aplikasi.

Melalui MORPHIA, pengguna dapat membuat proyek, membagikan tugas, mengatur jadwal, berkomunikasi dengan anggota tim, berbagi dokumen, serta melihat perkembangan proyek melalui dashboard dan fitur analitik.

## ✨ Fitur Utama

### 1. Dashboard
Menampilkan informasi ringkasan proyek dan aktivitas pengguna, meliputi:
- Jumlah proyek aktif.
- Total tugas.
- Tugas yang masih berjalan.
- Informasi tenggat waktu.
- Aktivitas terbaru tim.

### 2. Project Management
Digunakan untuk mengelola proyek, mulai dari:
- Membuat proyek baru.
- Melihat informasi proyek.
- Mengubah dan menghapus proyek.
- Mengelola anggota proyek.
- Mengatur prioritas dan status proyek.

### 3. Task Management
Membantu pengguna dalam mengatur pekerjaan, seperti:
- Membuat dan membagikan tugas.
- Menentukan penanggung jawab.
- Mengatur prioritas tugas.
- Menentukan tenggat waktu.
- Memantau status pekerjaan.
- Menambahkan komentar dan subtask.

### 4. Task Approval
Menyediakan mekanisme peninjauan tugas agar pekerjaan dapat diperiksa oleh pihak yang bertanggung jawab sebelum dinyatakan selesai.

### 5. Friends & Groups
Mendukung interaksi sosial antar pengguna melalui:
- Pencarian pengguna berdasarkan nama, username, atau NIM.
- Permintaan pertemanan.
- Pembuatan grup.
- Undangan anggota.
- Pengaturan peran anggota grup.

### 6. Team Chat & Group Chat
Menyediakan ruang komunikasi untuk mendukung koordinasi antaranggota proyek maupun anggota grup.

### 7. File Sharing
Memungkinkan pengguna mengunggah dan mengunduh dokumen atau berkas yang berkaitan dengan proyek.

### 8. Meetings
Digunakan untuk mengatur jadwal rapat, agenda, lokasi atau tautan rapat, peserta, serta catatan hasil pertemuan.

### 9. Analytics & Performance
Menyediakan informasi perkembangan proyek melalui:
- Statistik tugas.
- Persentase penyelesaian.
- Jumlah tugas berdasarkan status.
- Informasi progres setiap proyek.

### 10. Reports
Mendukung pembuatan laporan dan ekspor data dalam format:
- PDF
- Excel

### 11. Profile & Admin
Menyediakan pengelolaan profil pengguna dan fitur administrasi, termasuk pengaturan pengguna, peran, serta audit aktivitas sistem.

---

## 🖥️ Dokumentasi Tampilan Aplikasi

### 1. Halaman Login

<img width="686" height="397" alt="image" src="https://github.com/user-attachments/assets/0585ac39-be13-4eef-b3fd-c4f6a9db4736" />


Gambar 1.1 Tampilan halaman login MORPHIA sebagai pintu masuk pengguna sebelum mengakses aplikasi.

### 2. Dashboard

<img width="816" height="461" alt="image" src="https://github.com/user-attachments/assets/227a9bbb-6d52-47bf-a393-9fcf6e7e64b7" />


Gambar 1.2 Tampilan Dashboard MORPHIA yang menyajikan ringkasan proyek, tugas, aktivitas, dan informasi perkembangan pekerjaan.

### 3. Halaman Projects

<img width="566" height="293" alt="image" src="https://github.com/user-attachments/assets/1479c88b-d53c-4f67-8763-de2553d4e333" />


Gambar 1.3 Tampilan halaman Projects untuk mengelola dan melihat informasi proyek yang tersedia.

### 4. Halaman Analytics

<img width="1051" height="583" alt="image" src="https://github.com/user-attachments/assets/a6d2d7c4-dd65-4497-b189-406fccfac7fe" />


Gambar 1.4 Tampilan Analytics yang digunakan untuk melihat statistik dan perkembangan proyek serta tugas.

### 5. Halaman Group Details

<img width="1126" height="571" alt="image" src="https://github.com/user-attachments/assets/26bb6462-60d6-4547-8836-54d9af7ce93a" />


Gambar 1.5 Tampilan Group Details yang menampilkan informasi grup, anggota, NIM, dan peran masing-masing anggota.

### 6. Halaman Group Chat

<img width="1126" height="571" alt="image" src="https://github.com/user-attachments/assets/45eb8b93-1434-4f91-9910-73346d40e1a4" />


Gambar 1.6 Tampilan Group Chat sebagai ruang komunikasi antaranggota grup.

### 7. Admin Control Center

<img width="1125" height="632" alt="image" src="https://github.com/user-attachments/assets/29c695f5-fc00-43d6-b7af-b8b6c226399a" />


Gambar 1.7 Tampilan Admin Control Center untuk mengelola pengguna dan informasi administrasi sistem.

---

## 🛠️ Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python 3.11 | Bahasa pemrograman utama |
| PySide6 | Pembuatan antarmuka desktop |
| MySQL | Pengelolaan basis data |
| XAMPP | Server database lokal |
| SQLAlchemy | Penghubung dan pengelolaan query database |
| PyMySQL | Driver koneksi MySQL |
| Argon2 | Keamanan kata sandi |
| Pandas | Pengolahan data |
| OpenPyXL | Pembuatan file Excel |
| ReportLab | Pembuatan laporan PDF |
| Pillow | Pengolahan gambar |
| Matplotlib | Visualisasi data |

---

## 📂 Struktur Folder Proyek

```text
MORPHIA/
│
├── assets/
│   ├── logo/
│   ├── fonts/
│   └── wallpapers/
│
├── core/
│   ├── window.py
│   ├── theme.py
│   └── background.py
│
├── database/
│   ├── db.py
│   ├── morphia_schema.sql
│   ├── social_groups_migration.sql
│   └── group_chat_migration.sql
│
├── services/
│   └── auth.py
│
├── storage/
│   ├── avatars/
│   └── projects/
│
├── tests/
│   └── smoke_test.py
│
├── config.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## 💻 Dokumentasi Kode Program

### 1. Program Utama

File `main.py` merupakan titik awal untuk menjalankan aplikasi MORPHIA. File ini bertanggung jawab dalam proses inisialisasi aplikasi dan menampilkan jendela utama.

```python
python main.py
```

### 2. Koneksi Database

File `database/db.py` digunakan untuk mengatur koneksi aplikasi dengan database MySQL menggunakan SQLAlchemy dan PyMySQL.

### 3. Autentikasi Pengguna

File `services/auth.py` digunakan untuk menangani proses registrasi, login, pemeriksaan akun, dan verifikasi kata sandi menggunakan Argon2.

### 4. Antarmuka Aplikasi

File `core/window.py` berisi pengelolaan jendela utama, navigasi halaman, komponen antarmuka, dan interaksi antarfitur aplikasi.

---

## 🚀 Instalasi dan Cara Menjalankan

### 1. Persiapan

Pastikan perangkat telah memiliki:
- Python 3.11
- Visual Studio Code
- XAMPP
- MySQL

### 2. Clone Repository

```bash
git clone URL_REPOSITORY_GITHUB
```

Masuk ke direktori proyek:

```bash
cd MORPHIA
```

### 3. Membuat Virtual Environment

```bash
py -3.11 -m venv .venv
```

Aktifkan virtual environment:

```bash
.\.venv\Scripts\Activate.ps1
```

### 4. Instalasi Dependensi

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Konfigurasi Database

1. Buka XAMPP Control Panel.
2. Jalankan MySQL.
3. Buka phpMyAdmin melalui browser.
4. Import file `database/morphia_schema.sql`.
5. Siapkan file `.env` berdasarkan `.env.example`.
6. Sesuaikan konfigurasi database dengan MySQL lokal.

### 6. Menjalankan Aplikasi

Gunakan perintah berikut:

```bash
python main.py
```

Aplikasi MORPHIA akan dijalankan melalui jendela desktop.

---

## 🔐 Keamanan Sistem

MORPHIA menerapkan beberapa mekanisme keamanan, antara lain:

- Hashing kata sandi menggunakan Argon2.
- Validasi akun pengguna.
- Pengelolaan hak akses berdasarkan peran.
- Konfigurasi database melalui file `.env`.
- Pencatatan aktivitas administrasi melalui audit log.

**Catatan:** File `.env` berisi konfigurasi sensitif sehingga tidak boleh dibagikan atau diunggah ke repository publik.

---

## 🔮 Pengembangan Selanjutnya

Beberapa pengembangan yang dapat dilakukan pada MORPHIA di masa mendatang:

- Integrasi pengiriman email untuk reset kata sandi.
- Sinkronisasi data secara real-time.
- Pengembangan aplikasi ke server atau cloud.
- Peningkatan pengujian otomatis.
- Penyempurnaan struktur kode agar lebih modular.
- Pengembangan fitur kolaborasi tambahan.

---

## 👨‍💻 Informasi Proyek

| Keterangan | Informasi |
|---|---|
| Nama Aplikasi | MORPHIA |
| Jenis Aplikasi | Desktop Application |
| Bahasa Pemrograman | Python |
| Framework GUI | PySide6 |
| Database | MySQL |
| IDE | Visual Studio Code |
| Program Studi | Teknik Informatika |
| Institusi | Sekolah Tinggi Teknologi Bontang |
| Tahun Pengembangan | 2026 |

---

## 💜 Penutup

MORPHIA dikembangkan sebagai aplikasi yang mengintegrasikan pengelolaan proyek dan kolaborasi tim dalam satu lingkungan kerja digital.

Dengan berbagai fitur yang tersedia, diharapkan MORPHIA dapat membantu pengguna mengatur pekerjaan dengan lebih terstruktur, meningkatkan koordinasi antaranggota, serta mempermudah pemantauan perkembangan proyek.

**MORPHIA — Where Ideas Evolve into Progress.** 🦋

---
