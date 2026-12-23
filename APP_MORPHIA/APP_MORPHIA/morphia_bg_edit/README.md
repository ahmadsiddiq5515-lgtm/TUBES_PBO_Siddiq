# MORPHIA — Desktop Project & Team Management

Aplikasi desktop native Python + PySide6 dengan database MySQL (XAMPP), tema glassmorphism violet/cyan, logo kupu-kupu, autentikasi Argon2, dan workspace kolaborasi.

## Isi aplikasi
- Autentikasi: Sign in, Sign up, Argon2 password hashing.
- Dashboard: ringkasan proyek/tugas, proyek aktif, deadline, aktivitas.
- Projects: tambah, lihat, edit, hapus proyek; project membership.
- Tasks: tambah, lihat, hapus tugas; submit for review; komentar.
- Team: daftar anggota proyek dan penambahan anggota melalui NIM.
- Timeline: milestones.
- Analytics & Performance: statistik task dan ringkasan per proyek.
- Reports: ekspor PDF/Excel dan riwayat laporan.
- Notifications: reminder/notifikasi pribadi dan mark all read.
- Team Chat: ruang proyek dan pesan.
- File Sharing: upload/download file proyek ke penyimpanan lokal.
- Meetings: jadwal dan agenda meeting.
- Profile: edit nama, username, email, bio.
- Admin: user management, role management, overview, audit logs.
- Global search, dark/light mode.

## Instalasi Windows + XAMPP
1. Install Python 3.11, VS Code, dan XAMPP.
2. Jalankan MySQL dari XAMPP.
3. Buka `http://localhost/phpmyadmin`.
4. Pilih **Import**, pilih `database/morphia_schema.sql`, lalu klik **Import/Go**. Lakukan satu kali untuk database baru.
5. Duplikat `.env.example` dan ubah nama salinannya menjadi `.env`.
6. Isi DB_USER dan DB_PASSWORD sesuai akun MySQL lokal. Default XAMPP umumnya `root` tanpa password.
7. Buka folder MORPHIA di VS Code → Terminal → New Terminal.
8. Jalankan:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Membuat akun Admin pertama
Daftar akun melalui Sign Up. Setelah itu, di phpMyAdmin jalankan SQL berikut dan ganti username sesuai akunmu:

```sql
USE morphia_db;
UPDATE users SET role_id=(SELECT id FROM roles WHERE name='Admin') WHERE username='USERNAME_KAMU';
```

Logout lalu login kembali agar role Admin terbaca.

## Catatan penting
- Semua data operasional disimpan di MySQL. File yang diunggah disimpan pada folder `storage/projects` dan metadata disimpan di tabel `files`.
- Jangan hapus folder `storage` jika masih menyimpan lampiran.
- Backup database sebelum melakukan perubahan skema.
- Beberapa proses kolaborasi masih berupa workflow desktop lokal sederhana (chat polling/manual refresh, notifikasi in-app, file pada disk lokal); email reset password, sinkronisasi real-time lintas perangkat, dan deployment cloud memerlukan konfigurasi layanan tambahan.
- Role Admin bukan otomatis anggota proyek dan tidak otomatis diberi akses membaca DM privat.


## Visual refresh
The existing application code has been retained and its visual layer refreshed:
- atmospheric navy background with violet/cyan glow ribbons and subtle stars;
- translucent violet glass panels and luminous borders;
- refreshed top navigation, buttons, forms, tables, tabs, and progress bars;
- butterfly logo asset is resolved from the project folder, even if launched from another working directory;
- `.env` is loaded relative to the project folder.


## Pembaruan Profil dan Bahasa
- Antarmuka utama diperbarui dengan label Bahasa Indonesia untuk area profil dan kata sandi.
- Halaman menggunakan area gulir vertikal agar konten panjang dapat dijangkau.
- Profil mendukung pilih foto, hapus foto, pratinjau bingkai bulat, dan zoom sebelum menyimpan.
- Foto profil disimpan di `storage/avatars/user_<id>.png`; metadata avatar disimpan di tabel `user_profiles`.
- Pastikan Pillow terpasang (`pip install -r requirements.txt`).


## Pembaruan tampilan
- Latar aplikasi diperhalus dengan gradasi navy, ungu, dan aksen cyan agar lebih estetis.
- Bilah gulir vertikal dan horizontal dibuat terlihat dengan gaya MORPHIA. Setiap halaman menggunakan area gulir.
- Label navigasi dan judul halaman utama telah dilokalkan ke Bahasa Indonesia.
- Menu Profil mendukung pemilihan foto, pengaturan zoom/pembingkaian bulat, serta penghapusan foto profil.
- Catatan: beberapa istilah teknis dan status internal basis data tetap menggunakan nilai aslinya agar fungsi MySQL tidak rusak. Pengujian fungsi yang membutuhkan MySQL perlu dilakukan dengan XAMPP aktif dan basis data MORPHIA sudah diimpor.


## Perbaikan edit dan obrolan tim
- Tombol Ubah kini mendukung Proyek, Tugas, Linimasa, Rapat, dan Notifikasi.
- Form ubah mengambil data baris terpilih, mengisi nilai awal, lalu menyimpan perubahan ke basis data.
- Pilihan prioritas dan status ditampilkan dalam Bahasa Indonesia, tetapi tetap menyimpan nilai status asli yang dibutuhkan basis data.
- Obrolan tim kini memuat ruang yang dapat diakses anggota proyek, menampilkan pesan terbaru, memilih ruang aktif, dan menangani kegagalan kirim dengan pesan kesalahan.
- Saat membuat obrolan, anggota proyek ditambahkan ke daftar anggota ruang; ruang yang baru dipakai langsung dipilih setelah pembaruan.
- Pemeriksaan sintaks Python berhasil. Pengujian langsung fitur memerlukan XAMPP/MySQL aktif dan data proyek/akun di basis data.


## MORPHIA Brand Customization (Option A3)
- Brand font helper: `brand_font.py`
- Butterfly logo helper: `brand_logo.py`
- Logo image: `assets/logos/morphia_butterfly.png`
- Optional font file location: `assets/fonts/CormorantGaramond-Regular.ttf`
- Font setup notes: `assets/fonts/README.txt`

The logo image and brand typography are intentionally separate. Change the logo asset without changing the font, or edit `brand_font.py` without changing the butterfly image.


## Akun Administrator Awal
Saat aplikasi pertama kali dijalankan, MORPHIA akan membuat akun Admin jika database belum memiliki akun dengan role Admin.

- Username: `admin`
- Password awal: `MorphiaAdmin!2026`
- Email: `admin@morphia.local`
- NIM: `MORPHIA-ADMIN`

Untuk instalasi pribadi/produksi, ubah `MORPHIA_ADMIN_PASSWORD` di file `.env` sebelum menjalankan aplikasi pertama kali. Akun Admin yang sudah ada tidak akan ditimpa atau dibuat ulang.

## Halaman autentikasi
Register dan Forgot Password sekarang tampil sebagai halaman penuh di dalam jendela aplikasi, bukan dialog kecil. Forgot Password memeriksa akun dan memberi instruksi menghubungi Admin; pengiriman email reset belum diaktifkan.


## Friends & Groups (added)
After a successful login, MORPHIA creates the additive social/group tables if they do not exist:
`friendships`, `morphia_groups`, `morphia_group_members`, and `morphia_group_invites`.
The existing project/task tables are not modified.

Features included:
- Search users by full name, username, or NIM and send friend requests.
- Accept/reject incoming requests and cancel outgoing pending requests.
- View accepted friends and pending requests.
- Create groups; the creator is automatically assigned `Group Leader`.
- Invite accepted friends to a group and accept/reject group invitations.
- Assign group roles, transfer leadership, and leave a group (non-leaders).
- Group memberships and role history remain in the database.

The migration SQL is also provided at `database/social_groups_migration.sql` for manual review/import through phpMyAdmin.

\n## Dual-mode wallpapers\n
The four provided wallpapers are installed under `assets/backgrounds/`:
- `sidebar_light.png` and `dashboard_light.png` are used in Light Mode.
- `sidebar_dark.png` and `dashboard_dark.png` are used in Dark Mode.
The theme toggle switches both sidebar and dashboard wallpapers together.

## Group Chat & Export update
- Every new My Groups group automatically gets one linked Group Chat room.
- Existing groups get their room created/backfilled when My Groups is opened.
- Group Leaders can invite accepted Friends from the chat header; invitees receive a group invitation and are added to the same chat after accepting.
- PDF/Excel export now verifies the output file exists and is non-empty, records its absolute path in Reports, and offers a **Buka Folder** action to open the exact save location.
- The app applies the group-chat schema migration automatically after login. `database/group_chat_migration.sql` is included as a reference for the schema change.

### Group Chat management
- Group Leaders can select multiple accepted friends in the Invite Friends dialog.
- The chat header provides a Members view with active group members and roles.
- Group Leaders can delete the Group Chat room and its messages without deleting the My Group itself.
- A deleted group chat can be recreated from Group Detail using Recreate Group Chat.
- The application adds the `morphia_groups.chat_enabled` column automatically at login when missing.
