mzure - Discord Reminder Bot (MVP)
=================================

Struktur project:
- bot.py          -> kode utama (tanpa token hard-coded)
- tasks.json      -> daftar tugas (contoh terisi)
- requirements.txt
- Procfile        -> untuk Railway
- utils/scheduler.py -> helper (opsional)

Cara pakai lokal:
1. Install dependencies:
   pip install -r requirements.txt
2. Set token environment variable:
   - Linux/Mac: export DISCORD_TOKEN='YOUR_TOKEN_HERE'
   - Windows (Powershell): $env:DISCORD_TOKEN='YOUR_TOKEN_HERE'
3. Jalankan bot:
   python bot.py

Format tanggal (Indonesia style):
  D/M/YYYY HH:MM  (contoh: 7/10/2025 23:59)

Commands (prefix: t!):
- t!list
- t!add Nama Tugas | 7/10/2025 23:59 | Mata Kuliah
- t!remove <id>

Deployment ke Railway (ringkas):
1. Buat repository GitHub, push project ini.
2. Daftar / login ke https://railway.app
3. Buat New Project -> Deploy from GitHub, pilih repo.
4. Di Railway Project -> Settings / Variables, tambahkan:
   - DISCORD_TOKEN = (token botmu)
5. Railway akan otomatis menjalankan perintah di Procfile (worker: python bot.py)

NOTE:
- Pastikan bot sudah di-invite ke server dengan permission send/read messages.
- Ubah REMINDER_CHANNEL_NAME di bot.py jika channel beda nama.
- Bot akan melakukan pengecekan setiap 60 menit; untuk uji coba kamu bisa ubah nilai pada decorator @tasks.loop(minutes=...)
- Jangan bagikan token publik. Simpan di environment variables.
