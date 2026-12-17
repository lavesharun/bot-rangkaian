#!/usr/bin/env python3
# Bot Telegram TERPISAH khusus RANGKAIAN + JADWAL untuk Siluman v2.28.
# Bot kontrol Siluman versi khusus rangkaian: menu sederhana bersimbol,
# tetap bisa dikontrol manual, jadwal jalan sendiri pas jamnya.
# Jalan di HP user lewat Termux (Python stdlib saja, polling getUpdates).
# Siluman v2.28 TIDAK diubah. Bot meniru persis alur tap nama di aplikasi:
#   assign profil -> force-stop Worxspace -> pm clear -> jeda 1 detik ->
#   izinkan lagi semua izin Worxspace (pm clear me-reset izin) ->
#   copy bendel shared_prefs nama tujuan -> chown uid Worxspace ->
#   chmod -R 771 -> chcon context folder data Worxspace -> restorecon ->
#   sleep 2. Bendel kosong: pm clear saja, login manual bersih.
# Semua root lewat su --mount-master (fallback su -mm).
#
# Token TIDAK ada di file ini. User mengisi config.json sendiri di HP
# (lihat config.json.example). Bot hanya menerima perintah dari owner_id.
# Update jarak jauh: owner kirim dokumen bot.py caption /update, atau
# pencet tombol 🔄 Update Online (/updateonline) buat download bot.py
# dari update_url di config.json (mis. raw GitHub punya sendiri).
# Bot validasi, backup bot.py.bak, ganti atomik, lalu restart sendiri.
#
# PETA FILE (buat belajar / edit sendiri), urut dari atas ke bawah:
#   1. config + titik tombol  <- bagian yang paling sering diedit
#   2. offset + delay         <- ingatan pesan + lama tunggu screenshot
#   3. telegram               <- kirim pesan/foto/tombol ke Telegram
#   4. root                   <- jalanin perintah root di HP (su)
#   5. siluman                <- baca profil + ganti profil + pencet layar
#   6. perintah               <- arti tiap perintah /start /ganti dst
#   7. update bot             <- terima bot.py baru lewat Telegram
#   8. menu + aksi + loop     <- teks menu, aksi tombol, putaran utama bot
#   9. ocr                    <- bot baca tulisan di layar (tesseract)
#        perintah /ocr, /ocr <kata>, /ocr tunggu <kata>, tombol
#        OCR Baca Layar. Cari kata "def ocr" / "tunggu_tulisan".
#  10. struktur               <- bot baca daftar tombol dari sistem
#        perintah /struktur, /struktur <kata>, /pencet <nama>,
#        tombol Struktur Layar. Cari kata "def baca_struktur".
#  11. tap titik              <- /tap x y pencet titik bebas
#        buat tombol tanpa tulisan. Cari kata "def do_tap".
#  12. tandai layar           <- /tandai screenshot ditandai nomor
#        balas nomornya, bot pencet titik nomor itu.
#        Cari kata "def do_tandai".
#  13. rangkaian              <- /rangkaian pencet tombol berurutan
#        Ada 3 rangkaian: masuk, gas, turu. Langkahnya kamu
#        edit sendiri di langkah-masuk.txt / langkah-gas.txt /
#        langkah-turu.txt di folder bot (satu baris satu
#        perintah: nama tombol, "tunggu <detik>", atau
#        "tunggu teks <tulisan>"). File itu tidak ketimpa
#        update bot. Cari "langkah-masuk".
#  14. jadwal                 <- JADWAL jam + nama profil, thread
#        penjaga jam cek tiap 20 detik. Jadwal juga bisa
#        ditambah/dihapus lewat Telegram: /tambahjadwal,
#        /hapusjadwal, tombol ➕ Tambah Jadwal. Jadwal tambahan
#        tersimpan di jadwal-user.json. Jadwal sekali yang
#        sudah lewat/sudah jalan dipindah ke log-jadwal.txt
#        dan hilang dari daftar /jadwal. Cari kata JADWAL.
#  15. update online          <- tombol 🔄 Update Online, download
#        bot.py dari update_url config.json. Cari updateonline.
#  16. batch1 (2026-12-15)    <- /versi, tombol Stop Rangkaian
#        (/stop) + laporan akhir, edit langkah dari Telegram
#        (/langkah /editlangkah /tambahlangkah /hapuslangkah),
#        rangkaian nama sendiri (/buatrangkaian, file
#        langkah-<nama>.txt), gerakan geser/tahan/doubletap/
#        back/home/recent, titik persen tap% dkk. Menu utama
#        tetap 7 tombol. Cari kata VERSI_BOT / batch1.
#  17. hapusrangkaian        <- /hapusrangkaian <nama> hapus
#        rangkaian nama sendiri dari Telegram, pakai tombol
#        konfirmasi Ya/Batal. Rangkaian bawaan masuk/gas/turu
#        tidak bisa dihapus. File langkah-<nama>.txt (+ .bak)
#        dihapus; jadwal yang masih pakai rangkaian itu
#        bikin penghapusan ditolak.
#  18. batch2 (2026-12-16)    <- /kirimlangkah <nama> kirim file
#        langkah ke Telegram, kirim file langkah-<nama>.txt
#        caption /terimalangkah buat pasang dari Telegram,
#        /diagram <nama> alur langkah, /statushp baterai/
#        storage/RAM, /rollback balik ke bot.py.bak, dan
#        /layarmati nyala|mati layar mati sendiri habis
#        rangkaian (default mati). Menu tetap 7 tombol.
#  19. batch3 (2026-12-16)    <- langkah: set nama = nilai +
#        $nama, ulang N: <baris>, kalau teks <kata>: <baris>
#        (kalau tidak teks juga bisa). Deteksi popup di
#        laporan gagal, /ocrangka + /logangka, notif baterai/
#        storage otomatis, izin per orang lewat config
#        "izin", /pasangboot Termux:Boot, /kalibrasi titik
#        persen. Menu tetap 7 tombol.
#  20. simpanuser (2026-12-16) <- /simpanuser [nama]: copy
#        shared_prefs Worxspace AKTIF (habis login manual)
#        ke folder bundle profil Siluman pilihan. Bundle
#        lama tidak ditimpa tanpa konfirmasi tombol, dan
#        tetap disimpan sebagai shared_prefs.bak-<waktu>.
#        Owner saja. Siluman v2.28 tidak diubah.
#  21. matilayar (2026-12-18) <- /matilayar matikan layar HP
#        sekarang juga (alias /matikanlayar). Beda dengan
#        /layarmati nyala|mati yang mengatur layar mati
#        sendiri habis rangkaian. Kalau rangkaian/aksi lagi
#        jalan, /matilayar ditolak biar tugas tidak rusak.
#        Menu utama tetap 7 tombol.
# Komentar diawali tanda #. Baris komentar tidak dijalankan Python,
# jadi aman dibaca/ditambah. Hati-hati cuma sama baris tanpa #.

import base64
import datetime
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET

# Folder tempat bot.py ini berada. config.json, offset.json, dan
# delay.json ada di
# folder yang sama, jadi bot tetap jalan walau foldernya dipindah.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Versi bot: tampil di /start dan /versi. Ini bukti update
# benar-benar masuk di HP (bandingkan tulisan ini sesudah
# pencet Update Online / kirim bot.py caption /update).
VERSI_BOT = "2026-12-18-matilayar"
# config.json diisi user sendiri di HP: bot_token + owner_id.
# Token tidak pernah ditulis di file ini dan tidak pernah dicetak.
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
# Offset getUpdates persisten: tanpa ini, sesudah restart karena /update
# bot memproses pesan update yang sama berulang-ulang (loop).
OFFSET_PATH = os.path.join(BASE_DIR, "offset.json")
# Lama tunggu sebelum screenshot (perintah /delay). Pilihan user
# disimpan di delay.json supaya tetap kepakai habis bot restart.
DELAY_PATH = os.path.join(BASE_DIR, "delay.json")
# Status jadwal nyala/mati + jadwal terakhir yang sudah jalan,
# disimpan persisten biar habis restart tidak jalan dobel.
JADWAL_PATH = os.path.join(BASE_DIR, "jadwal.json")
# Jadwal tambahan yang diinput user lewat Telegram
# (/tambahjadwal atau tombol ➕ Tambah Jadwal). Persisten di file
# ini, digabung dengan JADWAL bawaan di bot.py pas dicek.
JADWAL_USER_PATH = os.path.join(BASE_DIR, "jadwal-user.json")
# Log jadwal sekali (bertanggal) yang sudah lewat/sudah jalan.
# Jadwal begitu dipindah ke file ini (tanggal jam profil hasil)
# dan dihapus dari daftar aktif /jadwal, biar daftarnya bersih.
# Jadwal harian (tanpa tanggal) tidak masuk log ini, tetap ada.
LOG_JADWAL_PATH = os.path.join(BASE_DIR, "log-jadwal.txt")
# Pilihan layar mati sendiri habis rangkaian (/layarmati).
LAYARMATI_PATH = os.path.join(BASE_DIR, "layarmati.json")
# Log angka hasil /ocrangka dan status notif otomatis.
LOG_ANGKA_PATH = os.path.join(BASE_DIR, "log-angka.txt")
NOTIF_PATH = os.path.join(BASE_DIR, "notif.json")
# Izin per orang dari config.json "izin": {id: [perintah]}.
# Kosong = owner-only seperti sebelumnya.
IZIN_PER_ORANG = {}
# Langkah rangkaian yang diedit user sendiri, satu baris satu
# perintah. Ada 3 rangkaian bernama masuk, gas, turu, masing-
# masing file sendiri. File terpisah dari bot.py, jadi update
# bot (caption /update maupun Update Online) TIDAK menimpa
# langkah user. Kalau file-nya belum ada, bot membuatkan
# contohnya sendiri. langkah.txt lama (sebelum ada 3 rangkaian)
# otomatis disalin jadi langkah-masuk.txt sekali, isinya utuh.
# Rangkaian bawaan yang selalu ada. Sejak batch1 user juga bisa
# bikin rangkaian nama sendiri (/buatrangkaian <nama>): file-nya
# langkah-<nama>.txt di folder bot, ditemukan otomatis dari
# folder itu. Nama valid cuma huruf kecil/angka/-/_ (maks 32),
# jadi tidak bisa keluar folder (../ dan slash ditolak).
RANGKAIAN_BAWAAN = ("masuk", "gas", "turu")
RANGKAIAN_NAMA = RANGKAIAN_BAWAAN  # nama lama, buat kompatibilitas
RANGKAIAN_DEFAULT = "masuk"
LANGKAH_PATH = os.path.join(BASE_DIR, "langkah.txt")  # file lama
LANGKAH_PATHS = {
    nama: os.path.join(BASE_DIR, "langkah-%s.txt" % nama)
    for nama in RANGKAIAN_BAWAAN
}

# Nama paket aplikasi. Ini alamat tetapnya, jangan diganti.
SILUMAN_PKG = "com.siluman.moto"
WORXSPACE_PKG = "com.gamatechno.worxspace"
STORE_PATH = "/data/data/com.siluman.moto/files/app_profiles.json"
LOGINS_DIR = "/data/data/com.siluman.moto/files/logins"
XSP_PATH = "/data/data/com.siluman.moto/shared_prefs/siluman_config.xml"
SDCARD_CONF = "/sdcard/siluman/assignment-com.gamatechno.worxspace.conf"
DEST_PREFS = "/data/data/com.gamatechno.worxspace/shared_prefs"
SHOT_PATH = "/data/local/tmp/siluman-bot-shot.png"
# Screenshot khusus OCR: file sementara yang dibaca tesseract,
# lalu dihapus lagi. Syarat OCR di Termux: pkg install tesseract.
OCR_SHOT_PATH = "/data/local/tmp/siluman-bot-ocr.png"
# File XML daftar elemen layar dari uiautomator dump (baca
# struktur). File sementara, dihapus lagi sesudah dibaca.
STRUKTUR_XML_PATH = "/data/local/tmp/siluman-bot-struktur.xml"
# Daftar izin cadangan Worxspace. Normalnya bot membaca daftar izin
# yang diminta Worxspace langsung dari HP (dumpsys package), jadi
# daftar ini hanya dipakai kalau bacaan itu gagal/kosong.
FALLBACK_PERMISSIONS = (
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.CAMERA",
    "android.permission.RECORD_AUDIO",
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.READ_MEDIA_IMAGES",
    "android.permission.READ_MEDIA_VIDEO",
    "android.permission.READ_MEDIA_AUDIO",
    "android.permission.READ_EXTERNAL_STORAGE",
    "android.permission.WRITE_EXTERNAL_STORAGE",
)
# Izin yang juga diset lewat appops. Kamera dan file itu izin
# runtime + appops: pm grant saja kadang belum cukup, appops-nya
# masih "ignore" jadi aplikasi tetap minta izin pas kamera/file
# dibuka. Makanya dua-duanya diset allow. Nama appops lebih pendek
# dari nama izin (tanpa awalan android.permission.).
APPOPS_ALLOW = (
    "CAMERA",
    "RECORD_AUDIO",
    "READ_EXTERNAL_STORAGE",
    "WRITE_EXTERNAL_STORAGE",
    "READ_MEDIA_IMAGES",
    "READ_MEDIA_VIDEO",
    "READ_MEDIA_AUDIO",
    "ACCESS_FINE_LOCATION",
    "ACCESS_COARSE_LOCATION",
    "POST_NOTIFICATIONS",
)
# Appops khusus yang dicoba pakai --uid (izin pengelola semua file).
# Ini usaha maksimal bot; Android kadang tetap menolaknya karena
# izin khusus, yang gagal diabaikan saja.
APPOPS_UID_ALLOW = (
    "MANAGE_EXTERNAL_STORAGE",
)
# Izin khusus pengelola file. Ini BUKAN izin runtime biasa, tidak
# bisa di-grant pakai pm grant, jadi pm grant-nya dilewati. Tapi
# appops --uid-nya tetap dicoba otomatis (APPOPS_UID_ALLOW di
# atas). Kalau Android tetap menolak, barulah harus diizinkan
# manual sekali di Pengaturan.
SPECIAL_PERMISSIONS = (
    "android.permission.MANAGE_EXTERNAL_STORAGE",
)
# =====================================================================
# TITIK TOMBOL DI LAYAR HP  <- INI YANG DIGANTI KALAU GANTI HP
# =====================================================================
# Angka X = posisi dari kiri layar, Y = posisi dari atas layar.
# Titik ini persis buat HP yang sekarang. HP lain layarnya beda,
# jadi tombolnya geser dan titiknya harus dicari ulang.
#
# Cara cari titik di HP baru:
#   Pengaturan -> Opsi pengembang -> nyalakan "Lokasi penunjuk".
#   Buka Worxspace, pencet tombolnya, angka X dan Y muncul di atas
#   layar. Tulis angka itu menggantikan angka lama di bawah ini.
#   Simpan file, kirim ke bot dengan caption /update. Selesai.
#
# --- 1. Tombol "Masuk" biru di layar login Worxspace (perintah /masuk)
MASUK_X = 512
MASUK_Y = 1251
# Cadangan lama cara proporsional (persen ukuran layar). Sekarang
# press_masuk() memakai titik persis MASUK_X/MASUK_Y di atas.
# Dua angka ini cuma dipakai tap_coordinates(), jangan dihapus.
MASUK_X_RATIO = 0.474
MASUK_Y_RATIO = 0.579
# --- 2. Tombol menu Presensi sesudah masuk (perintah /pres)
PRES_X = 409
PRES_Y = 414
# --- 3. Tombol Absen di dalam layar presensi (perintah /absen)
# Nama lamanya MASUKPRES, tombol di bot ditampilkan sebagai "Absen".
MASUKPRES_X = 539
MASUKPRES_Y = 604
# --- 4. Tombol Laporan (perintah /laporan dan tombol Laporan
# sesudah /masuk). Titik persis dari user, dari Lokasi penunjuk
# di HP sekarang. Ganti HP = cari titik baru, ubah dua angka ini.
# Catatan: Laporan dan Add Laporan itu dua tombol berbeda di
# Worxspace, titiknya beda, jadi dipisah di bot juga.
LAPORAN_X = 546
LAPORAN_Y = 1842
# --- 5. Tombol Add Laporan (perintah /addlaporan dan tombol
# Add Laporan sesudah /masuk). Titik persis dari user.
ADDLAPORAN_X = 545
ADDLAPORAN_Y = 1852
# --- 6. Tombol Cek Poin (perintah /cekpoin dan tombol Cek Poin
# sesudah /masuk). Titik persis dari user, pola sama kayak Laporan.
CEKPOIN_X = 647
CEKPOIN_Y = 1918
#
# =====================================================================
# LANGKAH RANGKAIAN  <- DIEDIT DI FILE langkah-*.txt, BUKAN DI SINI
# =====================================================================
# Ada 3 rangkaian: masuk (langkah-masuk.txt), gas
# (langkah-gas.txt), turu (langkah-turu.txt), semua di folder
# bot yang sama dengan bot.py ini, satu baris satu perintah.
# File itu TERPISAH dari bot.py, jadi pas bot di-update
# (caption /update atau Update Online) langkah editanmu TIDAK
# ketimpa. Kalau file-nya belum ada, bot membuatkan contohnya
# sendiri (Masuk, Presence). langkah.txt lama disalin sekali
# jadi langkah-masuk.txt, editan lamamu tidak hilang.
# Tombol ▶️ Jalan Rangkaian tanya dulu pilih rangkaian
# (masuk/gas/turu + nama sendiri dari /buatrangkaian).
# Jadwal juga menyimpan pilihan rangkaiannya; jadwal lama
# tanpa rangkaian dianggap rangkaian masuk.
#
# Isi tiap file langkah, satu baris satu perintah, contoh:
#   Masuk
#   tunggu 10
#   tunggu teks Presence
#   Presence
# Artinya:
#   - Baris nama tombol (contoh: Masuk) = bot tunggu tombol itu
#     muncul di struktur layar DAN sudah bisa dipencet, baru
#     pencet titik tengahnya. Tombol masih abu-abu/disabled =
#     ditunggu sampai aktif (maks 60 detik). Nama tombol tulis
#     PERSIS seperti yang muncul di /struktur, huruf besar/kecil
#     tidak masalah.
#   - tunggu <detik> (contoh: tunggu 10) = bot diam menunggu
#     sekian detik, baru lanjut langkah berikutnya.
#   - tunggu teks <tulisan> (contoh: tunggu teks Presence) =
#     bot nunggu tulisan itu muncul di layar (dicek dari
#     struktur, kalau belum ketemu dicek juga pakai OCR),
#     maks 60 detik, baru lanjut. Tidak muncul = rangkaian
#     berhenti jujur + screenshot, sisanya tidak jalan.
#   - Baris kosong dan baris diawali # diabaikan, bebas buat
#     catatan.
# Cara edit: buka langkah-masuk.txt / langkah-gas.txt /
# langkah-turu.txt pakai MT Manager di folder bot, tambah/hapus
# baris, simpan. Tidak usah update bot, rangkaian berikutnya
# langsung pakai isi terbaru.
# Contoh awal di bawah ini cuma dipakai buat membuat file
# langkah pertama kali; sesudah itu yang dipakai isi file-nya.
LANGKAH_RANGKAIAN = [
    "Masuk",
    "Presence",
]
# =====================================================================
# JADWAL OTOMATIS  <- INI YANG KAMU EDIT SENDIRI
# =====================================================================
# Pas jamnya tiba (jam HP), bot ganti ke profil itu, cek profil
# aktifnya benar, lalu jalanin rangkaian pilihan jadwal itu
# (masuk/gas/turu, jadwal lama tanpa pilihan = masuk) dan
# kirim screenshot bukti ke owner.
# Jadwal bawaan SENGAJA KOSONG, tidak ada contoh lagi biar tidak
# bingung. Isi jadwal sendiri lewat Telegram, tanpa edit file:
#   /tambahjadwal 04:16 Moto g45   (tiap hari)
#   /tambahjadwal 2026-12-15 04:16 Moto g45 (sekali, tanggal itu)
#   /hapusjadwal 2                 (hapus nomor dari /jadwal)
#   tombol ➕ Tambah Jadwal         (pilihan tanggal scroll
#     Hari ini/Besok/geser minggu-bulan atau Tiap Hari,
#     lalu jam, lalu profil, lalu rangkaian masuk/gas/turu)
#   /tambahjadwal gas 04:16 Moto g45 (rangkaian gas, tiap hari)
# Jadwal itu tersimpan persisten di jadwal-user.json dan tetap
# jalan walau bot restart / update.
# Jadwal sekali (bertanggal) yang sudah lewat atau sudah jalan
# dipindah ke file log-jadwal.txt di folder bot (tanggal jam
# profil hasil) dan dihapus dari daftar aktif, jadi /jadwal
# isinya cuma jadwal yang belum lewat. Jadwal harian tetap ada.
# Jadwal bisa dimatikan sementara pakai /jadwalmati (daftarnya
# tetap ada), dinyalakan lagi /jadwalnyala. Lihat daftar: /jadwal.
JADWAL = []
# =====================================================================
#
# ---------------------------------------------------------------------
# CARA TAMBAH TOMBOL BARU (pola 3 langkah, contoh generik)
# Tombol Laporan di atas sudah diterapkan pakai pola ini, jadi bisa
# dilihat contoh nyatanya: LAPORAN_X/Y, press_laporan(), /laporan.
# Buat tombol lain sesudahnya, polanya selalu sama:
#
# Langkah 1 - tambah titiknya di blok ini (angka contoh, ganti asli):
#   TOMBOLBARU_X = 123
#   TOMBOLBARU_Y = 456
#
# Langkah 2 - tambah fungsi pencetnya dekat press_presensi()
#             (cari tulisan "def press_presensi" di file ini):
#   def press_tombolbaru():
#       tap_screen(TOMBOLBARU_X, TOMBOLBARU_Y)
#       return TOMBOLBARU_X, TOMBOLBARU_Y
#
# Langkah 3 - tambah perintahnya di handle_command()
#             (cari tulisan 'if cmd == "pres"'), plus baris menunya
#             di teks MENU:
#   if cmd == "tombolbaru":
#       do_tombolbaru(tg, chat_id)
#       return
#
# Aksi do_* polanya: kabari -> pencet -> tunggu selama delay
# pilihan /delay (bawaan 10 detik) biar layar selesai loading
# -> screenshot -> tombol Back.
# Contoh nyatanya do_laporan() di file ini. Simpan, kirim caption
# /update, lalu tes perintah barunya.
# =====================================================================

# Kunci supaya ganti profil tidak jalan dua sekaligus.
switch_lock = threading.Lock()
# Kunci aksi besar (rangkaian manual/jadwal + ganti profil):
# cuma satu yang boleh jalan, biar jadwal tidak tabrakan manual.
aksi_lock = threading.Lock()
# Daftar profil terakhir yang ditampilkan per chat, untuk balas angka.
last_choices = {}
# Daftar tanda terakhir per chat dari /tandai, untuk balas nomor.
# Isinya daftar elemen bernomor; balas angka saja = pencet nomor itu.
last_tandai = {}
# Proses tambah jadwal lewat tombol per chat: pilihan tanggal
# scroll dulu (atau Tiap Hari), user ketik jam, bot tanya nama
# profil (tombol pilihan), simpan. Isinya {"tahap": "tanggal",
# "offset": 0} lalu {"tahap": "jam", "tanggal": ...} lalu
# {"tahap": "profil", "jam": "04:16", "tanggal": ...}.
# tanggal None = tiap hari.
pending_tambah_jadwal = {}
# Proses edit langkah lewat Telegram per chat (/editlangkah):
# bot nunggu pesan berikutnya berisi isi langkah baru banyak
# baris, atau kata "batal". Terpisah dari pending tambah
# jadwal di atas, dua proses tidak saling ganggu (mulai yang
# satu membatalkan yang lain biar tidak ambigu).
pending_edit_langkah = {}
# Keadaan rangkaian yang lagi jalan (manual maupun jadwal):
# event stop-nya + info nama/chat/sumber. Tombol Stop di pesan
# mulai rangkaian dan perintah /stop menyalakan event ini;
# mesin rangkaian mengeceknya di antara langkah dan selama
# menunggu, jadi berhenti secepat mungkin tanpa memotong tap
# yang sedang dieksekusi. Kosong = tidak ada rangkaian jalan.
rangkaian_stop_event = None
rangkaian_aktif_info = {}
rangkaian_thread = None
rangkaian_state_lock = threading.Lock()
# Kunci pindah jadwal lewat ke log-jadwal.txt: thread penjaga
# jam dan perintah /jadwal bisa membersihkan di saat yang sama,
# kunci ini biar satu jadwal tidak tercatat dobel di log.
jadwal_log_lock = threading.RLock()


# ---------------------------------------------------------------- config
# Baca config.json (token + owner_id). Salah isi = bot berhenti
# dengan pesan jelas, bukan jalan setengah-setengah.

# Bot rangkaian ini OWNER-ONLY: cuma owner_id di config.json yang
# dilayani. Daftar tambahan sengaja kosong, dan allowed_ids di
# config lama pun diabaikan (lihat load_config), biar tidak ada
# orang lain yang ikut menjalankan rangkaian/jadwal.
DEFAULT_ALLOWED_IDS = ()


def is_controller(sender, owner_id, allowed_ids=None):
    """True kalau pengirim owner atau controller tambahan."""
    if sender is None:
        return False
    if allowed_ids is None:
        allowed_ids = DEFAULT_ALLOWED_IDS
    return sender == owner_id or sender in allowed_ids


def load_config(path=CONFIG_PATH):
    if not os.path.exists(path):
        raise SystemExit(
            "config.json belum ada. Salin config.json.example jadi "
            "config.json, lalu isi token bot + owner ID kamu sendiri.")
    with open(path, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)
    token = str(cfg.get("bot_token", "")).strip()
    owner = cfg.get("owner_id", 0)
    if not token or "ISI" in token or ":" not in token:
        raise SystemExit("bot_token di config.json belum diisi dengan benar.")
    try:
        owner = int(owner)
    except (TypeError, ValueError):
        owner = 0
    if owner <= 0:
        raise SystemExit("owner_id di config.json belum diisi dengan benar.")
    # Izin per orang (batch3): config "izin": {"12345":
    # ["screenshot", "statushp"]} = orang itu cuma boleh
    # perintah itu. Tanpa "izin" bot tetap owner-only dan
    # allowed_ids config lama tetap diabaikan.
    izin = {}
    mentah_izin = cfg.get("izin") or {}
    if isinstance(mentah_izin, dict):
        for kunci, daftar in mentah_izin.items():
            try:
                uid = int(kunci)
            except (TypeError, ValueError):
                continue
            if uid > 0 and isinstance(daftar, list):
                izin[uid] = [str(x).strip().lower().lstrip("/")
                              for x in daftar if str(x).strip()]
    allowed_ids = tuple(izin.keys())
    # Link bot.py terbaru buat tombol 🔄 Update Online, diisi user
    # sendiri (mis. raw GitHub). Kosong = fitur belum diatur.
    update_url = str(cfg.get("update_url") or "").strip()
    return {"bot_token": token, "owner_id": owner,
            "allowed_ids": allowed_ids, "update_url": update_url,
            "izin": izin}


# ----------------------------------------------------------------- offset
# Offset = nomor pesan Telegram terakhir yang sudah diproses.
# Disimpan di offset.json supaya habis restart bot tidak mengulang
# pesan lama (dulu ini bikin balasan /update berulang-ulang).

def load_offset(path=OFFSET_PATH):
    """Offset getUpdates tersimpan, atau None kalau belum ada/rusak."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            offset = int(json.load(fh)["offset"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return offset if offset > 0 else None


def save_offset(offset, path=OFFSET_PATH):
    """Simpan offset atomik (tulis .tmp + fsync + os.replace)."""
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump({"offset": int(offset)}, fh)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, path)


# ------------------------------------------------------------------ delay
# Lama tunggu sebelum screenshot sesudah aksi (ganti/buka/masuk/
# pres/absen/laporan/addlaporan/cekpoin). User atur lewat /delay, pilihannya
# disimpan di delay.json di folder bot, dibaca lagi tiap bot start.
# Back tetap tunggu 3 detik dan jeda buka Worxspace sebelum tap
# Masuk tetap 5 detik; dua jeda itu tidak ikut pilihan /delay.

DELAY_CHOICES = (5, 10, 15, 20)  # pilihan detik yang boleh dipilih
DEFAULT_DELAY = 10               # bawaan kalau belum pernah diatur


def load_delay(path=DELAY_PATH):
    """Lama tunggu tersimpan, atau bawaan 10 kalau belum ada/rusak."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            delay = int(json.load(fh)["delay"])
    except (OSError, ValueError, KeyError, TypeError):
        return DEFAULT_DELAY
    return delay if delay in DELAY_CHOICES else DEFAULT_DELAY


def save_delay(delay, path=DELAY_PATH):
    """Simpan lama tunggu atomik (tulis .tmp + fsync + os.replace)."""
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump({"delay": int(delay)}, fh)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, path)


# Nilai yang sedang dipakai. Diisi dari delay.json saat bot start.
screenshot_delay = load_delay()


def get_screenshot_delay():
    """Lama tunggu screenshot yang sedang dipakai (detik)."""
    return screenshot_delay if screenshot_delay in DELAY_CHOICES \
        else DEFAULT_DELAY


def set_screenshot_delay(delay, path=DELAY_PATH):
    """Ganti lama tunggu + simpan. Nilai di luar pilihan ditolak."""
    global screenshot_delay
    try:
        delay = int(delay)
    except (TypeError, ValueError):
        return None
    if delay not in DELAY_CHOICES:
        return None
    save_delay(delay, path)
    screenshot_delay = delay
    return delay


def parse_delay_callback(data):
    """callback_data 'delay:15' -> 15, selain itu / tidak valid None."""
    data = str(data or "")
    if not data.startswith("delay:"):
        return None
    try:
        delay = int(data[6:])
    except ValueError:
        return None
    return delay if delay in DELAY_CHOICES else None


def delay_menu_keyboard(current=None):
    """Tombol pilihan lama tunggu: [5] [10] / [15] [20] detik."""
    if current is None:
        current = get_screenshot_delay()
    rows = []
    for pair in ((5, 10), (15, 20)):
        row = []
        for delay in pair:
            label = "%d detik" % delay
            if delay == current:
                label = "\u2713 " + label
            row.append({"text": label,
                        "callback_data": "delay:%d" % delay})
        rows.append(row)
    return {"inline_keyboard": rows}


def drop_backlog(tg, offset_path=OFFSET_PATH):
    """Start pertama tanpa offset: lewati update lama yang menumpuk.

    Ambil update terakhir (offset=-1), konfirmasi semuanya dengan
    offset sesudahnya, simpan, dan kembalikan offset itu. Antrean
    kosong: kembalikan None (poll berikutnya tanpa offset, update
    pertama yang masuk akan menyimpan offset-nya).
    """
    updates = tg.call("getUpdates", {"offset": -1, "timeout": 0},
                      timeout=45) or []
    if not updates:
        return None
    offset = max(u["update_id"] for u in updates) + 1
    tg.call("getUpdates", {"offset": offset, "timeout": 0}, timeout=45)
    save_offset(offset, offset_path)
    return offset


# ---------------------------------------------------------------- telegram
# Urusan kirim-kirim ke Telegram: pesan, foto, tombol inline.
# Token hanya dipakai di dalam kelas ini, tidak pernah dicetak.

class Telegram:
    def __init__(self, token):
        self._token = token
        self.base = "https://api.telegram.org/bot" + token

    def download_file(self, file_id, max_bytes):
        """Unduh dokumen Telegram. Token tidak pernah dicetak/dikembalikan."""
        info = self.call("getFile", {"file_id": file_id})
        file_path = (info or {}).get("file_path") or ""
        if not file_path:
            raise RuntimeError("file_path dari Telegram kosong")
        url = ("https://api.telegram.org/file/bot" + self._token
               + "/" + file_path)
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read(max_bytes + 1)
        return data

    def call(self, method, params=None, timeout=40):
        data = urllib.parse.urlencode(params or {}).encode("utf-8")
        req = urllib.request.Request(self.base + "/" + method, data=data)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if not payload.get("ok"):
            raise RuntimeError("Telegram %s gagal: %s"
                               % (method, payload.get("description", "?")))
        return payload.get("result")

    def send_message(self, chat_id, text, reply_markup=None):
        params = {"chat_id": chat_id, "text": text}
        if reply_markup is not None:
            params["reply_markup"] = json.dumps(reply_markup)
        return self.call("sendMessage", params)

    def answer_callback_query(self, callback_id, text=None):
        params = {"callback_query_id": callback_id}
        if text:
            params["text"] = text
        return self.call("answerCallbackQuery", params)

    def send_photo(self, chat_id, photo_bytes, caption):
        boundary = "----silumanbot" + uuid.uuid4().hex
        parts = []
        for name, value in (("chat_id", str(chat_id)), ("caption", caption)):
            parts.append(("--" + boundary + "\r\n"
                          'Content-Disposition: form-data; name="%s"\r\n\r\n'
                          "%s\r\n" % (name, value)).encode("utf-8"))
        parts.append(("--" + boundary + "\r\n"
                      'Content-Disposition: form-data; name="photo"; '
                      'filename="screenshot.png"\r\n'
                      "Content-Type: image/png\r\n\r\n").encode("utf-8"))
        parts.append(photo_bytes)
        parts.append(("\r\n--" + boundary + "--\r\n").encode("utf-8"))
        body = b"".join(parts)
        req = urllib.request.Request(
            self.base + "/sendPhoto", data=body,
            headers={"Content-Type":
                     "multipart/form-data; boundary=" + boundary})
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if not payload.get("ok"):
            raise RuntimeError("sendPhoto gagal: %s"
                               % payload.get("description", "?"))
        return payload.get("result")


    def send_document(self, chat_id, file_name, data, caption=""):
        """Kirim file (dokumen) ke Telegram, mis. langkah-gas.txt."""
        boundary = "----silumanbot" + uuid.uuid4().hex
        parts = []
        for name, value in (("chat_id", str(chat_id)),
                            ("caption", caption)):
            parts.append(("--" + boundary + "\r\n"
                          'Content-Disposition: form-data; '
                          'name="%s"\r\n\r\n'
                          "%s\r\n" % (name, value)).encode("utf-8"))
        parts.append(("--" + boundary + "\r\n"
                      'Content-Disposition: form-data; '
                      'name="document"; filename="%s"\r\n'
                      "Content-Type: text/plain\r\n\r\n"
                      % file_name).encode("utf-8"))
        parts.append(data)
        parts.append(("\r\n--" + boundary + "--\r\n")
                     .encode("utf-8"))
        body = b"".join(parts)
        req = urllib.request.Request(
            self.base + "/sendDocument", data=body,
            headers={"Content-Type":
                     "multipart/form-data; boundary=" + boundary})
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if not payload.get("ok"):
            raise RuntimeError("sendDocument gagal: %s"
                               % payload.get("description", "?"))
        return payload.get("result")


# ---------------------------------------------------------------- root
# Jalanin perintah sebagai root di HP. Semua lewat su --mount-master
# supaya sama seperti MT Manager; kalau HP menolak opsi itu,
# otomatis coba su -mm.

_ROOT_REJECTED = ("unknown option", "invalid option", "unrecognized",
                  "usage:", "mount-master", "bad option")


def _run_su_once(form, cmd, timeout):
    try:
        proc = subprocess.run(["su", form, "-c", cmd],
                              stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=timeout)
        return (proc.returncode,
                proc.stdout.decode("utf-8", "replace"),
                proc.stderr.decode("utf-8", "replace"))
    except FileNotFoundError:
        return -1, "", "perintah su tidak ditemukan (HP belum root?)"
    except subprocess.TimeoutExpired:
        return -1, "", "perintah root kehabisan waktu"


def run_su(cmd, timeout=60):
    """Root ruang utama seperti MT Manager / Siluman v2.28."""
    rc, out, err = _run_su_once("--mount-master", cmd, timeout)
    if rc != 0 and any(s in err.lower() for s in _ROOT_REJECTED):
        rc, out, err = _run_su_once("-mm", cmd, timeout)
    return rc, out, err


def shell_quote(value):
    return "'" + str(value).replace("'", "'\\''") + "'"


def write_file_root(path, text, chmod=None, chown_uid=None):
    """Tulis file via root (base64), tanpa mengubah isi selain yang diminta."""
    b64 = base64.b64encode(text.encode("utf-8")).decode("ascii")
    cmd = "mkdir -p %s && printf %%s %s | base64 -d > %s" % (
        shell_quote(os.path.dirname(path)), shell_quote(b64),
        shell_quote(path))
    if chown_uid:
        cmd += " && chown %d %s" % (chown_uid, shell_quote(path))
    if chmod:
        cmd += " && chmod %s %s" % (chmod, shell_quote(path))
    cmd += " && restorecon %s 2>/dev/null; true" % shell_quote(path)
    rc, _out, err = run_su(cmd)
    if rc != 0:
        raise RuntimeError("gagal menulis %s (rc=%d) %s"
                           % (path, rc, err.strip()[:200]))


def read_file_root(path):
    rc, out, err = run_su("cat %s" % shell_quote(path))
    if rc != 0:
        raise RuntimeError("gagal membaca %s (rc=%d) %s"
                           % (path, rc, err.strip()[:200]))
    return out


def package_uid(pkg):
    rc, out, _err = run_su(
        "dumpsys package %s | grep 'userId=' | head -n 1" % pkg)
    match = re.search(r"userId=([0-9]+)", out or "")
    uid = int(match.group(1)) if match else -1
    return uid if uid > 10000 else -1


# ---------------------------------------------------------------- siluman
# Baca daftar profil Siluman, ganti profil aktif, copy bendel login,
# buka Worxspace, pencet tombol di layar, ambil screenshot.
# Aplikasi Siluman-nya sendiri tidak diubah sama sekali.

def load_state():
    """Baca app_profiles.json Siluman (format asli v2.28)."""
    state = json.loads(read_file_root(STORE_PATH))
    if state.get("version") != 1 or not state.get("profiles"):
        raise RuntimeError("format data Siluman tidak dikenal")
    state.setdefault("assignments", {})
    state.setdefault("globalProperties", {})
    return state


def resolved_content(state, pkg=WORXSPACE_PKG):
    """Sama seperti ProfileStore.resolveConfig di Siluman v2.28."""
    profile_id = state.get("assignments", {}).get(pkg)
    profile = next((p for p in state["profiles"]
                    if p.get("id") == profile_id), None)
    if profile is None:
        return None
    content = str(profile.get("content", "")).strip()
    globals_ = state.get("globalProperties") or {}
    if globals_:
        content += "\n\n# Global runtime options\n"
        for key, value in globals_.items():
            content += "%s=%s\n" % (key, value)
    return content


def update_assignment(state, pkg, profile_id):
    """Set profil aktif; profil lain tidak disentuh."""
    new_state = json.loads(json.dumps(state))
    new_state.setdefault("assignments", {})[pkg] = profile_id
    return new_state


def build_xsp_xml(existing_text, pkg, content, profile_id, time_ms):
    """Cermin XSharedPreferences siluman_config.xml, seperti writeMirrors."""
    if existing_text and existing_text.strip():
        try:
            root = ET.fromstring(existing_text)
        except ET.ParseError:
            root = ET.Element("map")
    else:
        root = ET.Element("map")
    updates = {
        "cfg_" + pkg: ("string", content, None),
        "profile_" + pkg: ("string", profile_id, None),
        "time_" + pkg: ("long", None, str(time_ms)),
    }
    for child in list(root):
        if child.get("name") in updates:
            root.remove(child)
    for name, (tag, text, value) in updates.items():
        el = ET.SubElement(root, tag, {"name": name})
        if value is not None:
            el.set("value", value)
        else:
            el.text = text
    body = ET.tostring(root, encoding="unicode")
    return "<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n" \
        + body + "\n"


def assign_profile(state, profile):
    """Set profil aktif + cermin, persis assignProfile/writeMirrors v2.28."""
    new_state = update_assignment(state, WORXSPACE_PKG, profile["id"])
    siluman_uid = package_uid(SILUMAN_PKG)
    write_file_root(STORE_PATH,
                    json.dumps(new_state, indent=2, ensure_ascii=False),
                    chmod="600",
                    chown_uid=siluman_uid if siluman_uid > 0 else None)
    content = resolved_content(new_state)
    if content is None:
        raise RuntimeError("profil tujuan tidak ditemukan di data Siluman")
    try:
        existing_xsp = read_file_root(XSP_PATH)
    except RuntimeError:
        existing_xsp = ""
    xsp_xml = build_xsp_xml(existing_xsp, WORXSPACE_PKG, content,
                            profile["id"], int(time.time() * 1000))
    write_file_root(XSP_PATH, xsp_xml, chmod="644",
                    chown_uid=siluman_uid if siluman_uid > 0 else None)
    write_file_root(SDCARD_CONF, content, chmod="644")
    run_su("am broadcast -a com.siluman.moto.ACTION_CONFIG_CHANGED "
           ">/dev/null 2>&1; true")
    return new_state


def bundle_source(profile_id):
    """Sumber bendel seperti loginBundleSource v2.28. Hanya dibaca.

    Kembalikan (path, legacy, jumlah_file) atau (None, False, 0) bila
    bendel kosong.
    """
    bundle = "%s/%s/shared_prefs" % (LOGINS_DIR, profile_id)
    rc, out, _err = run_su(
        "find %s -type f 2>/dev/null | wc -l" % shell_quote(bundle))
    count = int(out.strip()) if rc == 0 and out.strip().isdigit() else 0
    if count > 0:
        return bundle, False, count
    legacy_dir = "%s/%s" % (LOGINS_DIR, profile_id)
    rc, out, _err = run_su(
        "find %s -maxdepth 1 -type f ! -name shared_prefs 2>/dev/null "
        "| wc -l" % shell_quote(legacy_dir))
    count = int(out.strip()) if rc == 0 and out.strip().isdigit() else 0
    if count > 0:
        return legacy_dir, True, count
    return None, False, 0


def build_copy_script(source, legacy, worxspace_uid):
    """Script copy bendel persis doSwitch v2.28."""
    lines = ["mkdir -p " + DEST_PREFS,
             "cp -r %s/. %s/" % (shell_quote(source), DEST_PREFS)]
    if legacy:
        lines.append("rm -rf " + DEST_PREFS + "/shared_prefs")
    lines.append("chown -R %d %s" % (worxspace_uid, DEST_PREFS))
    lines.append("chmod -R 771 " + DEST_PREFS)
    lines.append("CTX=$(ls -Zd /data/data/%s | awk '{print $1}')"
                 % WORXSPACE_PKG)
    lines.append('chcon -R "$CTX" ' + DEST_PREFS)
    lines.append("restorecon -R " + DEST_PREFS)
    lines.append("sleep 2")
    return "\n".join(lines) + "\n"


# --- Izin aplikasi Worxspace ---------------------------------------
# Kenapa ini perlu: ganti profil memakai "pm clear" (hapus data
# Worxspace). Selain login, pm clear juga me-reset izin runtime
# seperti aplikasi baru diinstall, jadi tiap Worxspace dibuka dia
# minta izin lagi: GPS, kamera, file, dan lain-lain. Kamera dan
# file itu izin runtime + appops, pm clear me-reset dua-duanya.
# Biar tidak nanya terus, bot mengizinkan lagi semua izin yang
# diminta Worxspace sesudah pm clear DAN tiap mau membuka
# Worxspace (/buka dan /masuk), pakai pm grant + appops allow.
# Ini hanya izin aplikasi, lokasi GPS-nya sendiri tidak disentuh.
def parse_requested_permissions(text):
    """Ambil daftar izin dari bagian "requested permissions" dumpsys.

    Keluaran `dumpsys package` bentuknya kurang lebih:
        requested permissions:
          android.permission.INTERNET
          android.permission.ACCESS_FINE_LOCATION
        install permissions:
          ...
    Jadi ambil baris-baris di bawah judul itu sampai judul bagian
    berikutnya. Kembalikan daftar nama izin tanpa duplikat.
    """
    permissions = []
    in_section = False
    section_indent = 0
    for line in (text or "").splitlines():
        stripped = line.strip()
        indent = len(line) - len(line.lstrip())
        if stripped == "requested permissions:":
            in_section = True
            section_indent = indent
            continue
        if not in_section:
            continue
        if stripped.endswith(":") and indent <= section_indent:
            break  # sudah masuk bagian berikutnya, berhenti
        # Nama izin bentuknya kata.kata.kata, mis.
        # android.permission.ACCESS_FINE_LOCATION. Baris lain
        # (mis. ada tanda ": granted=...") bukan nama izin murni.
        if re.fullmatch(r"[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+", stripped):
            if stripped not in permissions:
                permissions.append(stripped)
    return permissions


def grant_all_permissions():
    """Izinkan semua izin Worxspace. Tidak pernah menggagalkan switch.

    Baca daftar izin yang diminta Worxspace dari dumpsys package,
    lalu `pm grant` satu-satu lewat root yang sama, dilanjut
    `appops set ... allow` buat izin yang sering nyangkut
    (kamera, file, lokasi, mikrofon, notifikasi). Sebagian izin
    memang tidak bisa di-grant begini (izin signature, atau izin
    normal yang sudah otomatis aktif): yang gagal diabaikan saja.
    Izin khusus pengelola file (MANAGE_EXTERNAL_STORAGE) pm
    grant-nya dilewati, tapi appops --uid-nya tetap dicoba.
    Daftar dari dumpsys digabung FALLBACK_PERMISSIONS biar tidak
    ada izin file/kamera/lokasi yang kelewat. Kembalikan daftar
    izin yang dicoba diberikan. Fungsi ini tidak pernah melempar
    error keluar, jadi aman dipanggil sebelum aksi apa pun.
    """
    permissions = []
    try:
        rc, out, _err = run_su("dumpsys package " + WORXSPACE_PKG)
        if rc == 0:
            permissions = parse_requested_permissions(out)
    except Exception:
        permissions = []
    for perm in FALLBACK_PERMISSIONS:
        if perm not in permissions:
            permissions.append(perm)
    # Izin khusus (pengelola file) tidak bisa di-grant begini,
    # lewati saja biar tidak buang waktu.
    permissions = [perm for perm in permissions
                   if perm not in SPECIAL_PERMISSIONS]
    for permission in permissions:
        try:
            run_su("pm grant %s %s" % (WORXSPACE_PKG, permission))
        except Exception:
            pass  # izin ini gagal, lanjut izin berikutnya
    # pm grant saja kadang belum cukup buat kamera/file: appops-nya
    # masih "ignore". Set allow satu-satu, yang gagal diabaikan.
    for op in APPOPS_ALLOW:
        try:
            run_su("appops set %s %s allow" % (WORXSPACE_PKG, op))
        except Exception:
            pass  # appops ini gagal, lanjut berikutnya
    # Usaha terakhir buat izin semua file: appops pakai --uid.
    # Sering ditolak Android (izin khusus), gagal = abaikan.
    for op in APPOPS_UID_ALLOW:
        try:
            run_su("appops set --uid %s %s allow"
                   % (WORXSPACE_PKG, op))
        except Exception:
            pass
    return permissions


def switch_profile(profile):
    """Alur ganti profil v2.28. Kembalikan (bendel_kosong, jumlah_file)."""
    state = load_state()
    source, legacy, count = bundle_source(profile["id"])
    worxspace_uid = -1
    if source is not None:
        worxspace_uid = package_uid(WORXSPACE_PKG)
        if worxspace_uid <= 10000:
            raise RuntimeError("uid Worxspace tidak terbaca, berhenti "
                               "sebelum data disentuh")
    assign_profile(state, profile)
    run_su("am force-stop " + WORXSPACE_PKG)
    rc, _out, err = run_su("pm clear " + WORXSPACE_PKG)
    if rc != 0:
        raise RuntimeError("hapus data Worxspace gagal (rc=%d) %s"
                           % (rc, err.strip()[:200]))
    time.sleep(1)
    # pm clear barusan me-reset izin Worxspace, izinkan lagi semuanya
    # sekarang (sebelum bendel dicopy dan sebelum Worxspace dibuka),
    # supaya tidak minta izin GPS lagi tiap ganti profil. Bendel
    # kosong pun tetap diizinkan. Gagal grant tidak menggagalkan
    # ganti profil, lihat grant_all_permissions().
    grant_all_permissions()
    if source is None:
        return True, 0
    script = build_copy_script(source, legacy, worxspace_uid)
    rc, _out, err = run_su(script, timeout=120)
    if rc != 0:
        raise RuntimeError("copy bendel gagal (rc=%d) %s"
                           % (rc, err.strip()[:200]))
    return False, count


def simpan_bundle_dari_worxspace(profile):
    """Copy shared_prefs Worxspace aktif ke bundle profil ini.

    Buat profil baru yang bundle-nya masih kosong: user login
    manual dulu di Worxspace, lalu fungsi ini menyimpan
    shared_prefs aktifnya jadi bundle profil pilihan.
    Worxspace di-force-stop dulu biar file prefs selesai
    ditulis. Bundle lama (kalau ada) digeser jadi
    shared_prefs.bak-<waktu>, tidak dihapus. Kepemilikan +
    konteks SELinux disamakan dengan data Siluman.
    Kembalikan (jumlah_file, nama_backup_atau_None).
    """
    profile_id = str(profile.get("id") or "")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", profile_id):
        raise RuntimeError("id profil tidak aman: %s" % profile_id)
    siluman_uid = package_uid(SILUMAN_PKG)
    if siluman_uid <= 10000:
        raise RuntimeError("uid Siluman tidak terbaca, berhenti "
                           "sebelum data disentuh")
    run_su("am force-stop " + WORXSPACE_PKG)
    time.sleep(1)
    rc, out, _err = run_su(
        "find %s -type f 2>/dev/null | wc -l"
        % shell_quote(DEST_PREFS))
    jumlah = int(out.strip()) if rc == 0 and \
        out.strip().isdigit() else 0
    if jumlah == 0:
        raise RuntimeError(
            "shared_prefs Worxspace kosong bro. Login manual "
            "dulu di Worxspace sampai masuk beranda, baru "
            "/simpanuser lagi.")
    tujuan = "%s/%s/shared_prefs" % (LOGINS_DIR, profile_id)
    cap = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = tujuan + ".bak-" + cap
    lines = [
        "mkdir -p %s" % shell_quote(
            "%s/%s" % (LOGINS_DIR, profile_id)),
        "if [ -d %s ]; then mv %s %s; fi"
        % (shell_quote(tujuan), shell_quote(tujuan),
           shell_quote(backup)),
        "mkdir -p %s" % shell_quote(tujuan),
        "cp -r %s/. %s/" % (shell_quote(DEST_PREFS),
                            shell_quote(tujuan)),
        "chown -R %d %s" % (siluman_uid, shell_quote(
            "%s/%s" % (LOGINS_DIR, profile_id))),
        "chmod -R 771 %s" % shell_quote(tujuan),
        "CTX=$(ls -Zd /data/data/%s | awk '{print $1}')"
        % SILUMAN_PKG,
        'chcon -R "$CTX" %s' % shell_quote(
            "%s/%s" % (LOGINS_DIR, profile_id)),
        "restorecon -R %s" % shell_quote(
            "%s/%s" % (LOGINS_DIR, profile_id)),
    ]
    rc, _out, err = run_su("\n".join(lines) + "\n", timeout=120)
    if rc != 0:
        raise RuntimeError("copy bundle gagal (rc=%d) %s"
                           % (rc, err.strip()[:200]))
    _src, _legacy, tersimpan = bundle_source(profile_id)
    if tersimpan == 0:
        raise RuntimeError(
            "copy selesai tapi bundle tujuan tetap kosong, "
            "cek folder bundle profil ini di MT Manager")
    ada_backup = run_su("test -d %s" % shell_quote(backup))[0] == 0
    return tersimpan, (backup if ada_backup else None)


def do_simpanuser(tg, chat_id, arg, paksa=False):
    """/simpanuser [nama]: simpan login aktif ke bundle profil.

    Tanpa nama: tombol pilihan profil. Bundle sudah ada isi
    dan belum paksa: tanya konfirmasi timpa dulu.
    """
    state = load_state()
    if not str(arg or "").strip():
        rows = []
        for profile in state["profiles"]:
            _src, _legacy, count = bundle_source(profile["id"])
            label = "💾 %s (%s)" % (
                profile.get("name"),
                "bendel %d file" % count if count
                else "bendel kosong")
            rows.append([{"text": label,
                          "callback_data":
                              "simpanuser:" + str(profile["id"])}])
        tg.send_message(
            chat_id,
            "💾 Simpan login Worxspace aktif ke bundle profil "
            "mana bro? Pastikan sudah login manual akun itu "
            "di Worxspace sampai beranda. Pencet namanya:",
            reply_markup={"inline_keyboard": rows})
        return
    profile, problem = find_profile(state["profiles"], arg)
    if profile is None:
        # arg bisa id profil dari tombol.
        profile = next(
            (x for x in state["profiles"]
             if str(x.get("id")) == str(arg).strip()), None)
    if profile is None:
        tg.send_message(chat_id, "Gagal: " + str(problem),
                        reply_markup=main_menu_keyboard())
        return
    _src, _legacy, count = bundle_source(profile["id"])
    if count and not paksa:
        keyboard = {"inline_keyboard": [[
            {"text": "💾 Ya, timpa bundle %s" % profile.get("name"),
             "callback_data": "timpabundle:" + str(profile["id"])},
            {"text": "❌ Batal",
             "callback_data": "aksi:batalrangkaian"},
        ]]}
        tg.send_message(
            chat_id,
            "Bundle %s sudah ada isinya bro (%d file). Timpa "
            "dengan login Worxspace aktif sekarang? Bundle "
            "lama tetap disimpan sebagai cadangan "
            "shared_prefs.bak-<waktu>."
            % (profile.get("name"), count),
            reply_markup=keyboard)
        return
    tg.send_message(
        chat_id,
        "💾 Lagi simpan login aktif ke bundle %s bro, "
        "Worxspace ditutup dulu sebentar..."
        % profile.get("name"))
    try:
        jumlah, backup = simpan_bundle_dari_worxspace(profile)
    except Exception as exc:
        tg.send_message(chat_id, "Simpan bundle gagal: %s" % exc,
                        reply_markup=main_menu_keyboard())
        return
    pesan = ("✅ Bundle %s tersimpan bro, %d file. Sekarang "
             "profil ini bisa diganti seperti yang lain: "
             "/ganti %s" % (profile.get("name"), jumlah,
                            profile.get("name")))
    if backup:
        pesan += "\nBundle lama dicadangkan di %s" % backup
    tg.send_message(chat_id, pesan,
                    reply_markup=main_menu_keyboard())


def worxspace_sudah_di_depan():
    """True kalau Worxspace sudah jadi aplikasi foreground.

    Baca mCurrentFocus/mFocusedApp dari dumpsys window, cadangan
    topResumedActivity dari dumpsys activity. Gagal baca = False,
    nanti dibuka biasa.
    """
    pola = (
        r"(?:mCurrentFocus|mFocusedApp|topResumedActivity|"
        r"ResumedActivity)[^\n]*?([A-Za-z0-9_.]+)/")
    for perintah in ("dumpsys window windows",
                     "dumpsys activity activities"):
        try:
            rc, out, _err = run_su(perintah)
        except Exception:
            continue
        if rc != 0:
            continue
        ketemu = re.search(pola, out or "")
        if ketemu:
            return ketemu.group(1) == WORXSPACE_PKG
    return False


# Buka aplikasi Worxspace ke layar depan. Penting sebelum pencet
# tombol: kalau layar depan masih Telegram, tap-nya kena Telegram.
# Kalau Worxspace SUDAH di depan, jangan dibuka ulang: monkey
# launcher dulu bikin Worxspace nutup terus buka lagi tiap
# rangkaian jalan. Sekarang dicek dulu, sudah di depan langsung
# lanjut langkah. Belum di depan: am start activity utama
# dengan flag NEW_TASK|REORDER_TO_FRONT (0x10200000), jadi
# task lama dibawa ke depan, bukan bikin instance baru.
def open_worxspace():
    # Izin langsung diizinkan semua OTOMATIS tiap bot membuka
    # Worxspace, user tidak perlu pencet apa-apa. Ini jalur
    # tunggal pembuka aplikasi, jadi tidak ada aksi yang kelewat.
    grant_all_permissions()
    if worxspace_sudah_di_depan():
        return False  # sudah di depan, tidak dibuka ulang
    rc, _out, err = run_su(
        "am start -n %s/%s.MainActivity -f 0x10200000"
        % (WORXSPACE_PKG, WORXSPACE_PKG))
    if rc != 0:
        raise RuntimeError("gagal membuka Worxspace (rc=%d) %s"
                           % (rc, err.strip()[:200]))
    return True


def parse_wm_size(text):
    """Parse keluaran `wm size`. Kembalikan (lebar, tinggi) atau None.

    Format Android:
        Physical size: 1080x2400
        Override size: 720x1600   (hanya kalau resolusi diubah)
    Override yang dipakai input tap, jadi itu yang diutamakan.
    """
    found = {}
    for label, width, height in re.findall(
            r"(Physical|Override) size:\s*(\d+)x(\d+)", text or ""):
        found[label] = (int(width), int(height))
    size = found.get("Override") or found.get("Physical")
    if not size or size[0] <= 0 or size[1] <= 0:
        return None
    return size


def tap_coordinates(width, height, x_ratio=MASUK_X_RATIO,
                    y_ratio=MASUK_Y_RATIO):
    """Koordinat tap proporsional dari ukuran layar."""
    return (int(round(width * x_ratio)), int(round(height * y_ratio)))


def screen_size():
    rc, out, err = run_su("wm size")
    size = parse_wm_size(out) if rc == 0 else None
    if size is None:
        raise RuntimeError("ukuran layar tidak terbaca (rc=%d) %s"
                           % (rc, (err or out or "").strip()[:200]))
    return size



# --- Bangunkan layar -------------------------------------------------
# Layar mati = tap tidak kena tombol dan screenshot hasilnya hitam.
# Jadi sebelum aksi yang butuh layar, bot cek dulu layarnya nyala
# atau mati. Kalau mati, bot nyalakan (keyevent 224 = tombol power
# bangun) lalu geser ke atas buat buka kunci. Geser ini hanya
# berhasil kalau kunci layar TANPA PIN/pola/sidik jari; kalau pakai
# PIN, layar tetap terkunci dan aksi sesudahnya bisa gagal.
# Gagal bangunkan layar tidak menggagalkan aksi, cuma dicatat di log
# Termux, aksinya tetap dicoba jalan seperti biasa.
def screen_is_awake(text):
    """Baca keluaran dumpsys power/display. True nyala, False mati,
    None kalau tidak ketahuan dari teksnya."""
    text = text or ""
    if "mWakefulness=Awake" in text or "Display Power: state=ON" in text:
        return True
    if ("mWakefulness=Asleep" in text or "mWakefulness=Dozing" in text
            or "Display Power: state=OFF" in text):
        return False
    return None


def wake_screen():
    """Nyalakan layar + geser buka kunci kalau layar lagi mati.

    Kembalikan True kalau layar dibangunkan, False kalau sudah nyala
    atau gagal. Tidak pernah melempar error.
    """
    try:
        awake = None
        rc, out, _err = run_su("dumpsys power")
        if rc == 0:
            awake = screen_is_awake(out)
        if awake is None:
            rc, out, _err = run_su("dumpsys display")
            if rc == 0:
                awake = screen_is_awake(out)
        if awake:
            return False  # sudah nyala, tidak usah diapa-apakan
        # Layar mati (atau tidak ketahuan): pencet tombol bangun.
        # Keyevent 224 di layar yang sudah nyala tidak berpengaruh,
        # jadi aman dicoba walau keadaan layar tidak ketahuan.
        run_su("input keyevent 224")
        if awake is None:
            print("Keadaan layar tidak ketahuan, cuma kirim "
                  "keyevent bangun tanpa geser.", flush=True)
            return False
        time.sleep(1)
        # Geser dari tengah-bawah ke tengah-atas buat buka kunci
        # (tanpa PIN/pola). Ukuran layar dari wm size, kalau gagal
        # pakai koordinat umum HP 1080-an.
        try:
            width, height = screen_size()
        except Exception:
            width, height = 1080, 2160
        x = width // 2
        run_su("input swipe %d %d %d %d 300"
               % (x, int(height * 0.85), x, int(height * 0.35)))
        time.sleep(1)
        print("Layar dibangunkan + digeser buka kunci.", flush=True)
        return True
    except Exception as exc:  # bangun layar gagal, aksi tetap jalan
        print("Bangunkan layar gagal: %s" % exc, flush=True)
        return False

# Pencet layar di titik (x, y). Semua fungsi press_ di bawah
# ujung-ujungnya memanggil ini. Tambah tombol baru = copy pola
# press_presensi(), ganti nama + titiknya.
def tap_screen(x, y):
    rc, _out, err = run_su("input tap %d %d" % (x, y))
    if rc != 0:
        raise RuntimeError("tap layar gagal (rc=%d) %s"
                           % (rc, err.strip()[:200]))


def swipe_screen(x1, y1, x2, y2, durasi_ms=300):
    """Geser layar dari titik 1 ke titik 2 (input swipe)."""
    rc, _out, err = run_su(
        "input swipe %d %d %d %d %d" % (x1, y1, x2, y2, durasi_ms))
    if rc != 0:
        raise RuntimeError("geser layar gagal (rc=%d) %s"
                           % (rc, err.strip()[:200]))


def longpress_screen(x, y, durasi_ms=600):
    """Tahan titik itu: swipe dari titik ke titik yang sama."""
    swipe_screen(x, y, x, y, durasi_ms)


def doubletap_screen(x, y):
    """Tap dua kali cepat di titik yang sama."""
    tap_screen(x, y)
    time.sleep(0.15)
    tap_screen(x, y)


def press_keyevent(kode):
    """Tekan tombol sistem Android (back=4, home=3, recent=187)."""
    rc, _out, err = run_su("input keyevent %d" % kode)
    if rc != 0:
        raise RuntimeError("keyevent %d gagal (rc=%d) %s"
                           % (kode, rc, err.strip()[:200]))


def titik_persen(persen_x, persen_y, ukuran=None):
    """Persen layar (0-100) -> titik pixel (x, y).

    Contoh tap% 50 62 = tengah layar agak ke bawah, di HP apa
    pun. Dihitung dari ukuran layar asli (wm size), dibulatkan,
    dan di-clamp biar tidak keluar layar (100% = pixel terakhir).
    """
    lebar, tinggi = ukuran or screen_size()
    px = min(max(float(persen_x), 0.0), 100.0)
    py = min(max(float(persen_y), 0.0), 100.0)
    x = int(round(lebar * px / 100.0))
    y = int(round(tinggi * py / 100.0))
    return (min(max(x, 0), lebar - 1), min(max(y, 0), tinggi - 1))


def parse_persen_arg(arg):
    """Arg /tap% jadi (persen_x, persen_y) atau None kalau salah.

    Contoh benar: /tap% 50 62. Persen harus 0-100.
    """
    bagian = (arg or "").replace(",", " ").split()
    if len(bagian) != 2:
        return None
    try:
        px, py = float(bagian[0]), float(bagian[1])
    except ValueError:
        return None
    if not (0 <= px <= 100 and 0 <= py <= 100):
        return None
    return px, py


def press_masuk():
    """Pencet tombol Masuk di layar login Worxspace.

    Kembalikan (x, y, lebar, tinggi). Tidak menyentuh kredensial/login,
    hanya satu tap di posisi tombolnya.
    """
    width, height = screen_size()
    x, y = MASUK_X, MASUK_Y
    tap_screen(x, y)
    return x, y, width, height


# Pola fungsi pencet tombol: tap titiknya, kembalikan titiknya
# buat ditulis di caption screenshot.
def press_presensi():
    """Pencet tombol menu presensi sesudah masuk. Kembalikan (x, y)."""
    tap_screen(PRES_X, PRES_Y)
    return PRES_X, PRES_Y


def press_masukpres():
    """Pencet tombol Absen di layar presensi. Kembalikan (x, y)."""
    tap_screen(MASUKPRES_X, MASUKPRES_Y)
    return MASUKPRES_X, MASUKPRES_Y


def press_laporan():
    """Pencet tombol Laporan. Kembalikan (x, y)."""
    tap_screen(LAPORAN_X, LAPORAN_Y)
    return LAPORAN_X, LAPORAN_Y


def press_addlaporan():
    """Pencet tombol Add Laporan. Kembalikan (x, y)."""
    tap_screen(ADDLAPORAN_X, ADDLAPORAN_Y)
    return ADDLAPORAN_X, ADDLAPORAN_Y


def press_cekpoin():
    """Pencet tombol Cek Poin. Kembalikan (x, y)."""
    tap_screen(CEKPOIN_X, CEKPOIN_Y)
    return CEKPOIN_X, CEKPOIN_Y


# Back tidak pakai titik layar, tapi tombol Back Android (keyevent 4).
def press_back():
    """Tekan tombol Back Android lewat root."""
    rc, _out, err = run_su("input keyevent 4")
    if rc != 0:
        raise RuntimeError("tombol Back gagal (rc=%d) %s"
                           % (rc, err.strip()[:200]))


# Foto layar HP sekarang, hasilnya dikirim ke Telegram sebagai bukti.
def screenshot_bytes():
    rc, _out, err = run_su(
        "screencap -p %s && chmod 644 %s"
        % (shell_quote(SHOT_PATH), shell_quote(SHOT_PATH)))
    if rc != 0:
        raise RuntimeError("screenshot gagal (rc=%d) %s"
                           % (rc, err.strip()[:200]))
    try:
        with open(SHOT_PATH, "rb") as fh:
            data = fh.read()
    finally:
        run_su("rm -f " + shell_quote(SHOT_PATH))
    if not data:
        raise RuntimeError("screenshot kosong (layar terkunci?)")
    return data


# --- OCR: bot baca tulisan di layar ---------------------------------
# OCR = screenshot layar, gambarnya dibaca tesseract jadi teks.
# Gratis dan lokal: gambar tidak dikirim ke server mana pun, cuma
# hasil teksnya yang dibalas ke Telegram. Syarat di Termux:
#   pkg install tesseract
# Polanya sama dengan contoh belajar-ocr/ocr.py yang sudah terbukti
# jalan di HP: bahasa ind+eng kalau ada, kalau tidak eng, kalau
# tidak ada juga pakai bawaan tesseract.
class OcrError(RuntimeError):
    """OCR gagal (tesseract belum ada / gagal baca / screenshot gagal)."""


def bahasa_tesseract():
    """Pilih bahasa bacaan: ind+eng kalau ada, kalau tidak eng."""
    hasil = subprocess.run(["tesseract", "--list-langs"],
                           capture_output=True, text=True)
    daftar = hasil.stdout.split()
    if "ind" in daftar and "eng" in daftar:
        return "ind+eng"
    if "eng" in daftar:
        return "eng"
    return None  # pakai bawaan tesseract


# Mode baca tesseract (--psm = cara tesseract membagi gambar jadi
# potongan tulisan). Satu mode saja sering kelewatan tulisan tombol
# yang berdiri sendiri, contoh tombol "Masuk": mode bawaan mengira
# gambar itu halaman penuh, jadi tulisan kecil yang sendirian bisa
# dianggap bukan tulisan. Makanya dibaca 3 cara lalu hasilnya
# digabung: bawaan (halaman biasa), --psm 6 (satu blok tulisan
# rapat), --psm 11 (tulisan menyebar, cocok buat label tombol).
# Baris yang sama dari beberapa mode cuma diambil sekali.
OCR_MODE_PSM = (None, 6, 11)


def ocr_teks_dari_gambar(path_gambar):
    """Baca tulisan dari file gambar pakai tesseract. Kembalikan teks.

    Dibaca beberapa mode --psm (lihat OCR_MODE_PSM) lalu digabung,
    supaya tulisan tombol yang kelewatan di satu mode ketangkap di
    mode lain. Satu mode gagal tidak apa-apa asal ada yang berhasil;
    semua gagal = lempar OcrError dengan alasan jujur.
    """
    if shutil.which("tesseract") is None:
        raise OcrError(
            "Tesseract belum terinstall di Termux. Install dulu:\n"
            "pkg install tesseract\n"
            "lalu kirim /ocr lagi.")
    bahasa = bahasa_tesseract()
    baris_unik = []
    sudah = set()
    error_terakhir = None
    for psm in OCR_MODE_PSM:
        perintah = ["tesseract", path_gambar, "stdout"]
        if bahasa:
            perintah += ["-l", bahasa]
        if psm is not None:
            perintah += ["--psm", str(psm)]
        hasil = subprocess.run(perintah, capture_output=True, text=True)
        if hasil.returncode != 0:
            error_terakhir = (hasil.stderr.strip()[:300]
                              or "rc=%d" % hasil.returncode)
            continue
        for baris in hasil.stdout.splitlines():
            bersih = baris.strip()
            kunci = bersih.lower()
            if bersih and kunci not in sudah:
                sudah.add(kunci)
                baris_unik.append(bersih)
    if not baris_unik and error_terakhir:
        raise OcrError("Tesseract gagal membaca gambar: %s"
                       % error_terakhir)
    return "\n".join(baris_unik)


def baca_tulisan_layar():
    """Screenshot layar sekarang, baca tulisannya, kembalikan teks.

    File screenshot sementaranya selalu dihapus sesudah dibaca.
    """
    rc, _out, err = run_su(
        "screencap -p %s && chmod 644 %s"
        % (shell_quote(OCR_SHOT_PATH), shell_quote(OCR_SHOT_PATH)))
    if rc != 0:
        raise OcrError("Screenshot buat OCR gagal (rc=%d) %s"
                       % (rc, err.strip()[:200]))
    try:
        return ocr_teks_dari_gambar(OCR_SHOT_PATH)
    finally:
        run_su("rm -f " + shell_quote(OCR_SHOT_PATH))


def baca_tulisan_area(x, y, lebar_area=900, tinggi_area=360):
    """OCR tulisan di sekitar titik (x, y) saja. Kembalikan teks.

    Buat "tunggu teks <x> <y> <kata>": screenshot dipotong di
    sekitar titik itu (dilebarkan 2x biar huruf kecil kebaca),
    lalu dibaca tesseract. File sementaranya selalu dihapus.
    Pillow belum ada = baca seluruh layar (tetap jalan).
    """
    try:
        from PIL import Image
    except ImportError:
        return baca_tulisan_layar()
    gambar = Image.open(io.BytesIO(screenshot_bytes())).convert("RGB")
    lebar, tinggi = gambar.size
    x1 = min(max(int(x - lebar_area // 2), 0), lebar - 1)
    y1 = min(max(int(y - tinggi_area // 2), 0), tinggi - 1)
    x2 = min(max(int(x + lebar_area // 2), x1 + 1), lebar)
    y2 = min(max(int(y + tinggi_area // 2), y1 + 1), tinggi)
    potongan = gambar.crop((x1, y1, x2, y2))
    potongan = potongan.resize(
        (potongan.width * 2, potongan.height * 2))
    path = os.path.join(BASE_DIR, ".ocr-area.png")
    try:
        potongan.save(path, format="PNG")
        return ocr_teks_dari_gambar(path)
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def _normal_tulisan(teks):
    """Kecilkan huruf, buang tanda baca, rapikan spasi.

    Contoh: "Masuk!" -> "masuk", "Ma-suk" -> "ma suk". Biar pencarian
    tidak gagal cuma gara-gara tanda baca nempel di kata.
    """
    huruf = [ch.lower() if ch.isalnum() else " " for ch in (teks or "")]
    return " ".join("".join(huruf).split())


def _jarak_edit(a, b):
    """Jarak edit (Levenshtein): berapa huruf beda antara a dan b.

    "masuk" vs "masuk" = 0, "masuk" vs "masukk" = 1,
    "masuk" vs "masuk" yang satu hurufnya kebaca lain = 1 juga.
    """
    if abs(len(a) - len(b)) > 1:
        return 2  # sudah pasti lebih dari 1, tidak usah dihitung
    baris = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        baru = [i]
        for j, cb in enumerate(b, 1):
            baru.append(min(baris[j] + 1, baru[j - 1] + 1,
                            baris[j - 1] + (ca != cb)))
        baris = baru
    return baris[-1]


def cari_baris_tulisan(teks, kata):
    """Baris yang cocok dengan kata, pencarian dibuat lentur.

    OCR tidak selalu baca persis: huruf besar/kecil bisa beda, tanda
    baca bisa nempel, kata bisa nempel kata lain ("MasukSekarang")
    atau kepisah ("Ma suk"), dan satu huruf bisa salah baca
    ("Masulk"). Semua itu tetap dianggap ketemu. Hasil diurutkan
    dari yang paling mirip: persis dulu, baru nempel/kepisah, baru
    yang salah 1 huruf (khusus kata 4 huruf ke atas, kata pendek
    terlalu gampang salah cocok).
    """
    kata_norm = _normal_tulisan(kata)
    if not kata_norm:
        return []
    kata_rapat = kata_norm.replace(" ", "")
    cocok = []  # (skor, urutan, baris) skor kecil = paling mirip
    for urutan, baris in enumerate((teks or "").splitlines()):
        bersih = baris.strip()
        if not bersih:
            continue
        baris_norm = _normal_tulisan(bersih)
        if kata_norm in baris_norm:
            cocok.append((0, urutan, bersih))
        elif kata_rapat in baris_norm.replace(" ", ""):
            cocok.append((1, urutan, bersih))
        elif len(kata_rapat) >= 4 and " " not in kata_norm and any(
                _jarak_edit(kata_rapat, token) <= 1
                for token in baris_norm.split()):
            cocok.append((2, urutan, bersih))
    cocok.sort()
    return [baris for _skor, _urutan, baris in cocok]


# Batas aman satu pesan Telegram itu 4096 huruf; teks OCR dipotong
# di bawah itu supaya balasan tidak ditolak Telegram.
OCR_MAKS_HURUF = 3500


def potong_teks_ocr(teks, maks=OCR_MAKS_HURUF):
    teks = (teks or "").strip()
    if len(teks) <= maks:
        return teks
    return teks[:maks].rstrip() + "\n... (dipotong, teksnya kepanjangan)"


def format_hasil_ocr(teks, kata=None):
    """Susun balasan /ocr: ada kata = KETEMU/TIDAK, tanpa kata = teks."""
    if kata:
        baris = cari_baris_tulisan(teks, kata)
        if baris:
            isi = "\n".join("  " + b for b in baris)
            return potong_teks_ocr(
                'Kata "%s" KETEMU di layar, di baris:\n%s' % (kata, isi))
        # Tidak ketemu: sertakan cuplikan yang terbaca, biar user
        # bisa lihat sendiri kebacanya apa (mungkin beda tulisan).
        cuplikan = potong_teks_ocr(teks, maks=1000)
        if cuplikan:
            return ('Kata "%s" TIDAK ketemu di layar.\n\n'
                    "Yang terbaca kira-kira begini:\n%s\n\n"
                    "Coba /ocr tanpa kata buat lihat semua tulisan "
                    "yang terbaca." % (kata, cuplikan))
        return ('Kata "%s" TIDAK ketemu di layar, dan tidak ada '
                "tulisan terbaca sama sekali. Coba /ocr tanpa kata "
                "buat memastikan layarnya kebaca." % kata)
    bersih = potong_teks_ocr(teks)
    return ("Tulisan yang terbaca di layar:\n\n" + bersih
            if bersih else "Tidak ada tulisan terbaca di layar.")


def tunggu_tulisan(kata, timeout=30, interval=2, baca=None,
                   tidur=None, sekarang=None, stop_event=None):
    """Tunggu sampai kata muncul di layar. Kembalikan True/False.

    Cara kerjanya: screenshot + OCR, cari katanya. Belum ketemu?
    Tunggu `interval` detik, coba lagi, sampai `timeout` detik habis.
    Ini pengganti nebak delay: bot lanjut pas tulisannya BENAR-BENAR
    muncul, bukan sesudah sekian detik tebakan.

    Belum dipakai mengubah urutan pencet yang sudah terbukti jalan;
    sekarang dipakai perintah /ocr tunggu <kata>. Nanti bisa dipasang
    sebelum pencet tombol, contoh:
        if tunggu_tulisan("Presensi", timeout=30):
            press_presensi()
    """
    baca = baca or baca_tulisan_layar
    tidur = tidur or time.sleep
    sekarang = sekarang or time.monotonic
    batas = sekarang() + timeout
    while True:
        if stop_event is not None and stop_event.is_set():
            return False  # distop user, pemanggil yang membedakan
        teks = baca()
        if cari_baris_tulisan(teks, kata):
            return True
        sisa = batas - sekarang()
        if sisa <= 0:
            return False
        # Ada stop_event: tidur diiris pendek biar stop cepat
        # terasa, tidak nunggu interval penuh.
        tidur(min(interval, sisa, 0.25)
              if stop_event is not None else min(interval, sisa))


# --- Struktur: bot baca daftar tombol dari sistem -------------------
# Ini cara paling canggih yang gratis: Android sendiri yang kasih
# daftar isi layar (nama tombol + posisinya) lewat uiautomator dump.
# Bot tidak nebak dari gambar kayak OCR, dan tidak perlu titik X Y
# tetap: tombol geser atau ganti HP, titiknya ikut sendiri.
# Sudah terbukti kebaca di Worxspace HP user, termasuk tombol Masuk
# + titiknya (contoh belajar-struktur/struktur.py).
# Perintahnya: /struktur, /struktur <kata>, /pencet <nama>.
class StrukturError(RuntimeError):
    """Baca struktur gagal (dump gagal / XML tidak terbaca)."""


def titik_tengah_bounds(bounds):
    """'[x1,y1][x2,y2]' -> (x_tengah, y_tengah) atau None.

    Bounds itu kotak elemen di layar: pojok kiri-atas (x1,y1) dan
    pojok kanan-bawah (x2,y2). Titik pencetnya tengah-tengah kotak.
    """
    angka = re.findall(r"-?\d+", bounds or "")
    if len(angka) != 4:
        return None
    x1, y1, x2, y2 = (int(a) for a in angka)
    return ((x1 + x2) // 2, (y1 + y2) // 2)


def parse_struktur_xml(teks_xml):
    """XML uiautomator -> daftar elemen yang ada tulisannya.

    Tiap elemen: tulisan (text atau content-desc), bounds mentah,
    tengah (titik pencet), bisa_dipencet, enabled, kelas, fokus,
    password. Elemen tanpa tulisan dilewati, KECUALI kolom teks
    (EditText): kolom kosong tetap dicatat buat perintah ketik.
    enabled=False artinya tombolnya abu-abu/disabled, belum boleh
    dipencet. Atribut enabled tidak ada = dianggap True (aktif),
    itu bawaan Android.
    """
    try:
        akar = ET.fromstring(teks_xml)
    except Exception as exc:
        raise StrukturError("XML struktur tidak terbaca: %s" % exc)
    elemen = []
    for node in akar.iter("node"):
        teks = (node.get("text") or "").strip()
        desc = (node.get("content-desc") or "").strip()
        tulisan = teks or desc
        kelas = (node.get("class") or "").split(".")[-1]
        if not tulisan and kelas != "EditText":
            continue
        bounds = node.get("bounds") or ""
        elemen.append({
            "tulisan": tulisan,
            "teks": teks,
            "desc": desc,
            "bounds": bounds,
            "tengah": titik_tengah_bounds(bounds),
            "bisa_dipencet": node.get("clickable") == "true",
            "enabled": node.get("enabled") != "false",
            "kelas": kelas,
            "fokus": node.get("focused") == "true",
            "password": node.get("password") == "true",
        })
    return elemen


def baca_struktur():
    """Minta daftar elemen layar ke Android. Kembalikan daftar elemen.

    Polanya sama dengan belajar-struktur/struktur.py: uiautomator
    dump via root ke file sementara, baca XML-nya, hapus filenya.
    Gagal = lempar StrukturError dengan alasan jujur.
    """
    rc, _out, err = run_su(
        "uiautomator dump %s && chmod 644 %s"
        % (shell_quote(STRUKTUR_XML_PATH),
           shell_quote(STRUKTUR_XML_PATH)))
    if rc != 0:
        raise StrukturError(
            "Gagal ambil struktur layar (rc=%d) %s. Cek layar "
            "nyala, tidak terkunci, izin root Termux aktif."
            % (rc, err.strip()[:200]))
    try:
        with open(STRUKTUR_XML_PATH, "r", encoding="utf-8",
                  errors="replace") as fh:
            teks_xml = fh.read()
    except OSError as exc:
        raise StrukturError("File struktur tidak terbaca: %s" % exc)
    finally:
        run_su("rm -f " + shell_quote(STRUKTUR_XML_PATH))
    if not teks_xml.strip():
        raise StrukturError("Struktur layar kosong dari sistem.")
    return parse_struktur_xml(teks_xml)


def cari_elemen_struktur(elemen, kata):
    """Elemen yang cocok dengan kata, paling cocok duluan.

    Lentur kayak pencarian OCR: huruf besar/kecil dan tanda baca
    diabaikan, satu kata boleh diambil dari kalimat panjang
    ("tunggu teks okee" ketemu di kalimat "... okee ..."), kata
    nempel/kepisah tetap ketemu, salah 1 huruf juga (kata 4 huruf
    ke atas). Urutan: persis, mengandung, nempel/kepisah, salah
    1 huruf; di kelompok sama yang bisa dipencet duluan.
    """
    kata_norm = _normal_tulisan(kata)
    if not kata_norm:
        return []
    kata_rapat = kata_norm.replace(" ", "")
    cocok = []
    for urutan, e in enumerate(elemen or []):
        tulisan_norm = _normal_tulisan(e.get("tulisan"))
        if not tulisan_norm:
            continue
        if tulisan_norm == kata_norm:
            skor = 0
        elif kata_norm in tulisan_norm:
            skor = 1
        elif kata_rapat in tulisan_norm.replace(" ", ""):
            skor = 2
        elif len(kata_rapat) >= 4 and " " not in kata_norm and any(
                _jarak_edit(kata_rapat, token) <= 1
                for token in tulisan_norm.split()):
            skor = 3
        else:
            continue
        cocok.append((skor, 0 if e.get("bisa_dipencet") else 1,
                      urutan, e))
    cocok.sort(key=lambda item: item[:3])
    return [e for _skor, _klik, _urutan, e in cocok]


def kotak_bounds(bounds):
    """'[x1,y1][x2,y2]' -> (x1, y1, x2, y2) atau None."""
    angka = re.findall(r"-?\d+", bounds or "")
    if len(angka) != 4:
        return None
    return tuple(int(a) for a in angka)


def elemen_dekat_titik(elemen, x, y, maks_jarak=250):
    """Elemen yang kotaknya di titik itu / dekat titik itu.

    Buat "tunggu teks <x> <y> <kata>": tulisan kalimat panjang
    kotaknya besar, titik user ada di dalam kotak itu = jarak 0.
    Di luar kotak, jaraknya ke tepi kotak terdekat.
    """
    hasil = []
    for e in elemen or []:
        kotak = kotak_bounds(e.get("bounds"))
        if kotak:
            x1, y1, x2, y2 = kotak
            dx = max(x1 - x, 0, x - x2)
            dy = max(y1 - y, 0, y - y2)
            jarak = (dx * dx + dy * dy) ** 0.5
        elif e.get("tengah"):
            cx, cy = e["tengah"]
            jarak = ((cx - x) ** 2 + (cy - y) ** 2) ** 0.5
        else:
            continue
        if jarak <= maks_jarak:
            hasil.append(e)
    return hasil


def _baris_elemen(e):
    tengah = e.get("tengah")
    posisi = "%d,%d" % tengah if tengah else "?"
    pencet = "bisa dipencet" if e.get("bisa_dipencet") else "-"
    return "- %s titik %s %s" % (e.get("tulisan"), posisi, pencet)


def format_hasil_struktur(elemen, kata=None):
    """Susun balasan /struktur: daftar, atau KETEMU/TIDAK + titik."""
    if not elemen:
        return ("Struktur layar KOSONG bro, tidak ada elemen "
                "bertulisan. Aplikasinya mungkin menggambar layar "
                "sendiri. Coba /ocr buat baca tulisannya.")
    if kata:
        ketemu = cari_elemen_struktur(elemen, kata)
        if ketemu:
            isi = "\n".join(_baris_elemen(e) for e in ketemu)
            return potong_teks_ocr(
                'Kata "%s" KETEMU di struktur layar:\n%s'
                % (kata, isi))
        cuplikan = potong_teks_ocr(
            "\n".join(_baris_elemen(e) for e in elemen), maks=1000)
        return ('Kata "%s" TIDAK ketemu di struktur layar.\n\n'
                "Yang ada di layar kira-kira:\n%s\n\n"
                "Coba /struktur tanpa kata buat lihat semua."
                % (kata, cuplikan))
    bertulisan = [e for e in elemen if e.get("tulisan")]
    isi = "\n".join(_baris_elemen(e) for e in bertulisan)
    return potong_teks_ocr(
        "Tombol/tulisan di layar (%d):\n%s" % (len(bertulisan), isi))


def pencet_nama(nama, elemen=None):
    """Pencet elemen bernama itu. Kembalikan elemennya atau None.

    Ini pencet pakai nama, bukan titik tetap: titiknya diambil dari
    struktur layar saat itu juga. Tidak ketemu (atau ketemu tapi
    tidak ada titiknya) = tidak pencet apa-apa, kembalikan None.
    """
    if elemen is None:
        elemen = baca_struktur()
    for e in cari_elemen_struktur(elemen, nama):
        if e.get("tengah"):
            tap_screen(e["tengah"][0], e["tengah"][1])
            return e
    return None


# ---------------------------------------------------------------- perintah
# Arti tiap perintah Telegram dan tombol inline. Fungsi kecil-kecil
# di sini cuma memilah teks/tombol, aksinya ada di do_switch dkk
# di bagian bawah file.

def parse_command(text):
    """Kembalikan (perintah, argumen). Perintah tanpa '/' dan tanpa @bot."""
    text = (text or "").strip()
    if not text.startswith("/"):
        return None, ""
    head, _sep, rest = text.partition(" ")
    cmd = head[1:].split("@", 1)[0].lower()
    return cmd, rest.strip()


def find_profile(profiles, query):
    """Cari profil dari nama/id, tidak peka huruf besar-kecil."""
    q = (query or "").strip().lower()
    if not q:
        return None, "tulis namanya, contoh: /ganti Irwan"
    for profile in profiles:
        if q in (str(profile.get("name", "")).lower(),
                 str(profile.get("id", "")).lower()):
            return profile, None
    partial = [p for p in profiles
               if q in str(p.get("name", "")).lower()
               or q in str(p.get("id", "")).lower()]
    if len(partial) == 1:
        return partial[0], None
    if len(partial) > 1:
        names = ", ".join(str(p.get("name")) for p in partial)
        return None, "nama kurang jelas, cocok dengan: " + names
    return None, "profil '%s' tidak ditemukan, cek /profil" % query.strip()


def profile_choice_data(profiles, active_id, counts):
    """Daftar bernomor + tombol inline. Kembalikan (teks, keyboard, ids)."""
    lines = ["Pilih profil, pencet tombolnya atau balas angkanya:"]
    rows = []
    ids = []
    for number, profile in enumerate(profiles, start=1):
        profile_id = str(profile.get("id"))
        name = str(profile.get("name"))
        count = counts.get(profile_id, 0)
        status = []
        if profile_id == active_id:
            status.append("aktif")
        status.append("bendel %d file" % count if count else "bendel kosong")
        label = "%d. %s (%s)" % (number, name, ", ".join(status))
        lines.append(label)
        rows.append([{"text": label,
                      "callback_data": "ganti:" + profile_id}])
        ids.append(profile_id)
    return "\n".join(lines), {"inline_keyboard": rows}, ids


def parse_number_choice(text):
    """Angka saja (mis. '2') -> int, selain itu None."""
    text = (text or "").strip()
    if re.fullmatch(r"[0-9]+", text):
        return int(text)
    return None


def resolve_number_choice(ids, number):
    """Nomor pilihan -> id profil, atau None kalau di luar daftar."""
    if number is None or number < 1 or number > len(ids or []):
        return None
    return ids[number - 1]


def parse_callback_data(data):
    """callback_data 'ganti:<id>' -> id profil, selain itu None."""
    data = str(data or "")
    if data.startswith("ganti:") and data[6:]:
        return data[6:]
    return None


def parse_menu_callback(data):
    """callback_data menu sesudah /masuk dan presensi.

    Yang diterima: 'pres' (Presensi), 'laporan' (Laporan),
    'addlaporan' (Add Laporan), 'cekpoin' (Cek Poin),
    'masukpres' (Absen), 'back' (Back).
    Selain itu None.
    """
    data = str(data or "")
    return data if data in ("pres", "laporan", "addlaporan",
                            "cekpoin", "masukpres", "back") else None


def presensi_menu_keyboard():
    """Tombol menu sesudah /masuk, disusun dua baris biar tidak sempit.

    Baris 1: [Presensi] [Laporan] [Add Laporan]
    Baris 2: [Cek Poin] [Back]
    "text" adalah tulisan di tombol, "callback_data" kode yang
    dikirim balik ke bot kalau tombolnya dipencet. Kode "laporan"
    menjalankan do_laporan(), "addlaporan" do_addlaporan(),
    "cekpoin" do_cekpoin(); semua ditangkap di handle_callback().
    Tiap daftar [...] di dalam inline_keyboard adalah satu baris.
    Catatan: menu ini sedang tidak dikirim sesudah /masuk atas
    permintaan user (lihat komentar di alur /masuk); fungsinya
    sengaja dipertahankan supaya gampang dihidupkan lagi.
    """
    return {"inline_keyboard": [
        [
            {"text": "Presensi", "callback_data": "pres"},
            {"text": "Laporan", "callback_data": "laporan"},
            {"text": "Add Laporan", "callback_data": "addlaporan"},
        ],
        [
            {"text": "Cek Poin", "callback_data": "cekpoin"},
            {"text": "Back", "callback_data": "back"},
        ],
    ]}


def masukpres_menu_keyboard():
    """Tombol [Masuk] [Back] yang ditawarkan sesudah presensi."""
    return {"inline_keyboard": [[
        {"text": "Absen", "callback_data": "masukpres"},
        {"text": "Back", "callback_data": "back"},
    ]]}


def back_menu_keyboard():
    """Tombol [Back] saja (tombol lama, tetap dipertahankan)."""
    return {"inline_keyboard": [[
        {"text": "Back", "callback_data": "back"},
    ]]}


# --- Menu utama / menu kontrol --------------------------------------
# Tampilan bot sekarang dua tingkat:
#   Menu utama: [Ganti Device] [Kontrol Aplikasi]
#   Kontrol Aplikasi: hanya tombol kontrol aplikasi + Back Menu.
#     Pilihan ganti device TIDAK ada di tampilan ini, dan sesudah
#     aksi jalan menu kontrol tampil lagi, jadi tetap di mode
#     kontrol sampai [Back Menu] dipencet.
#   Ganti Device: daftar profil + [Back Menu].
# Kode tombol (callback_data) diberi awalan jelas: "menu:..." buat
# pindah tampilan, "aksi:..." buat menjalankan kontrol aplikasi.
# Semua ditangkap di handle_callback().

def reply_menu_keyboard():
    """Tombol [Menu] kecil persisten di kiri bawah kolom chat.

    Ini reply keyboard Telegram (nempel di bawah kolom ketik, bukan
    di dalam pesan). Dipencet, Telegram mengirim teks "Menu" ke bot,
    lalu bot menampilkan menu utama lagi. resize_keyboard bikin
    tombolnya kecil, is_persistent bikin dia tidak hilang.
    """
    return {"keyboard": [[{"text": "Menu"}]],
            "resize_keyboard": True,
            "is_persistent": True}


def main_menu_keyboard():
    """Menu sederhana bersimbol, khusus rangkaian + jadwal."""
    status = "Nyala" if jadwal_aktif() else "Mati"
    return {"inline_keyboard": [
        [{"text": "▶️ Jalan Rangkaian", "callback_data": "aksi:rangkaian"}],
        [{"text": "🕐 Jadwal", "callback_data": "aksi:jadwal"},
         {"text": "➕ Tambah Jadwal",
          "callback_data": "aksi:tambahjadwal"}],
        [{"text": "👤 Ganti Profil", "callback_data": "menu:ganti"}],
        [{"text": "📸 Screenshot", "callback_data": "aksi:screenshot"}],
        [{"text": "⏸️ Jadwal Mati/Nyala: " + status,
          "callback_data": "aksi:jadwaltoggle"}],
        [{"text": "🔄 Update Online",
          "callback_data": "aksi:updateonline"}],
    ]}


def control_menu_keyboard():
    """Sesudah aksi, menu sederhana yang sama tampil lagi."""
    return main_menu_keyboard()


# ------------------------------------------------------------ update bot
# Terima file bot.py baru dari owner lewat Telegram (caption
# /update), cek dulu filenya benar bot ini, backup versi lama jadi
# bot.py.bak, ganti, lalu bot restart sendiri pakai versi baru.

BOT_PATH = os.path.join(BASE_DIR, "bot.py")
MAX_UPDATE_BYTES = 512 * 1024
# Penanda bot ini: file update wajib mengandung semuanya, supaya file
# Python lain yang tidak sengaja terkirim tidak menggantikan bot.
UPDATE_MARKERS = ("Bot kontrol Siluman", "/profil", "/ganti",
                  "com.gamatechno.worxspace", "owner_id")


def validate_update(file_name, data):
    """Validasi file bot.py baru. Kembalikan (ok, alasan).

    Tidak mengubah apa pun di disk.
    """
    if os.path.basename(str(file_name or "")) != "bot.py":
        return False, "nama file harus bot.py"
    if not data:
        return False, "file kosong"
    if len(data) > MAX_UPDATE_BYTES:
        return False, "file terlalu besar (%d byte, maks %d)" % (
            len(data), MAX_UPDATE_BYTES)
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return False, "isi file bukan teks UTF-8"
    missing = [m for m in UPDATE_MARKERS if m not in text]
    if missing:
        return False, "penanda bot tidak lengkap, kurang: " + ", ".join(missing)
    try:
        compile(text, "bot.py", "exec")
    except SyntaxError as exc:
        return False, "kode Python rusak (baris %s: %s)" % (
            exc.lineno, exc.msg)
    return True, "ok"


def apply_update(data, bot_path=BOT_PATH):
    """Backup bot.py lama ke bot.py.bak, lalu ganti atomik."""
    backup_path = bot_path + ".bak"
    if os.path.exists(bot_path):
        with open(bot_path, "rb") as fh:
            old = fh.read()
        with open(backup_path, "wb") as fh:
            fh.write(old)
    tmp_path = bot_path + ".new"
    with open(tmp_path, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, bot_path)


def is_update_caption(caption):
    cmd, _arg = parse_command(caption or "")
    return cmd == "update"


def handle_update_document(tg, chat_id, document, before_restart=None):
    """Owner kirim dokumen bot.py caption /update -> ganti + restart.

    Restart hanya setelah balasan sukses terkirim dan before_restart()
    jalan (menyimpan offset, supaya pesan /update ini tidak diproses
    lagi sesudah restart). Gagal validasi: tidak ada yang diganti.
    """
    file_name = document.get("file_name") or ""
    file_size = document.get("file_size") or 0
    if os.path.basename(str(file_name)) != "bot.py":
        tg.send_message(chat_id, "Update gagal: nama file harus bot.py, "
                                 "tidak ada yang diganti.")
        return False
    if file_size and file_size > MAX_UPDATE_BYTES:
        tg.send_message(chat_id, "Update gagal: file terlalu besar, "
                                 "tidak ada yang diganti.")
        return False
    data = tg.download_file(document["file_id"], MAX_UPDATE_BYTES)
    ok, reason = validate_update(file_name, data)
    if not ok:
        tg.send_message(chat_id, "Update gagal: %s. "
                                 "Tidak ada yang diganti." % reason)
        return False
    apply_update(data)
    tg.send_message(chat_id, "Update bot.py berhasil (%d byte). "
                             "Bot lama disimpan jadi bot.py.bak. "
                             "Bot restart sekarang, kirim /start "
                             "beberapa detik lagi." % len(data))
    if before_restart is not None:
        before_restart()
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable] + sys.argv)
    return True  # tidak tercapai kalau execv berhasil


# ------------------------------------------------------- update online
# Tombol 🔄 Update Online / perintah /updateonline: bot download
# bot.py terbaru dari update_url di config.json (link raw GitHub
# punya user sendiri), validasi sama persis kayak /update file,
# backup .bak, ganti atomik, restart. Gagal = tidak ada yang diganti.
# JANGAN taruh token/config.json di GitHub, yang diupload bot.py saja.

UPDATE_URL_CONTOH = "https://raw.githubusercontent.com/USER/REPO/main/bot.py"


def load_update_url(path=CONFIG_PATH):
    """Baca update_url dari config.json. Kosong/rusak -> "".

    Dibaca tiap tombol dipencet, jadi habis edit config.json tidak
    perlu restart bot dulu.
    """
    try:
        with open(path, "r", encoding="utf-8") as fh:
            cfg = json.load(fh)
    except (OSError, ValueError):
        return ""
    return str(cfg.get("update_url") or "").strip()


def download_update_online(url):
    """Download bot.py dari url HTTPS. Kembalikan bytes.

    Lempar ValueError dengan alasan bahasa Indonesia kalau gagal.
    Baca paling banyak MAX_UPDATE_BYTES+1 biar file raksasa tidak
    menghabiskan memori HP.
    """
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("update_url harus link https:// yang benar")
    # Anti-cache: GitHub raw suka menyajikan versi lama
    # beberapa menit. Tambah penanda waktu di link +
    # header no-cache biar selalu dapat file terbaru.
    pisah = "&" if "?" in url else "?"
    url = "%s%st=%d" % (url, pisah, int(time.time()))
    request = urllib.request.Request(
        url, headers={"User-Agent": "bot-rangkaian-update",
                      "Cache-Control": "no-cache",
                      "Pragma": "no-cache"})
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:
            return resp.read(MAX_UPDATE_BYTES + 1)
    except (urllib.error.URLError, OSError) as exc:
        raise ValueError("download gagal: %s" % exc)


def do_update_online(tg, chat_id, before_restart=None, url=None,
                     downloader=None, bot_path=BOT_PATH,
                     restart_func=None):
    """Update satu tombol dari update_url. Owner-only (dicek pemanggil).

    downloader/restart_func cuma buat tes lokal; pemakaian asli
    download HTTPS + restart proses sendiri.
    """
    if url is None:
        url = load_update_url()
    if not url:
        tg.send_message(
            chat_id,
            "🔄 Update Online belum diatur bro.\n\n"
            "Isi update_url di config.json (edit via MT Manager), "
            "contoh:\n"
            '"update_url": "%s"\n\n'
            "Itu link raw bot.py di GitHub kamu sendiri. "
            "Jangan taruh token/config.json di GitHub, yang "
            "diupload bot.py saja." % UPDATE_URL_CONTOH)
        return False
    tg.send_message(chat_id, "🔄 Lagi download bot.py terbaru...")
    try:
        data = (downloader or download_update_online)(url)
    except Exception as exc:
        tg.send_message(chat_id, "Update online gagal: %s. "
                                 "Tidak ada yang diganti." % exc)
        return False
    ok, reason = validate_update("bot.py", data)
    if not ok:
        tg.send_message(chat_id, "Update online gagal: %s. "
                                 "Tidak ada yang diganti." % reason)
        return False
    try:
        with open(bot_path, "rb") as fh:
            if fh.read() == data:
                tg.send_message(chat_id, "Bot sudah versi yang sama "
                                         "dengan online bro, tidak "
                                         "perlu update.")
                return False
    except OSError:
        pass
    apply_update(data, bot_path=bot_path)
    tg.send_message(chat_id, "🔄 Update online berhasil (%d byte). "
                             "Bot lama disimpan jadi bot.py.bak. "
                             "Bot restart sekarang, kirim /start "
                             "beberapa detik lagi." % len(data))
    if before_restart is not None:
        before_restart()
    sys.stdout.flush()
    if restart_func is not None:
        restart_func()
    else:
        os.execv(sys.executable, [sys.executable] + sys.argv)
    return True  # tidak tercapai kalau execv berhasil


# Teks menu /start. Tambah perintah baru? Tambah barisnya di sini
# juga biar muncul di menu. Tulisan "Bot kontrol Siluman", /profil,
# /ganti, com.gamatechno.worxspace, owner_id di file ini adalah
# penanda validasi /update: jangan dihapus, nanti update ditolak.
MENU = ("Bot rangkaian Siluman\n"
        "Versi bot: " + VERSI_BOT + "\n\n"
        "/rangkaian — jalanin langkah sekarang\n"
        "/jadwal — lihat jadwal\n"
        "/tambahjadwal — jadwal baru\n"
        "/ganti — pilih profil\n"
        "/screenshot — foto layar HP\n"
        "/matilayar — matikan layar sekarang\n"
        "/jadwalmati /jadwalnyala\n"
        "/updateonline — update bot\n\n"
        "/simpanuser — simpan login baru\n"
        "/bantuan — semua perintah")

BANTUAN = (
    "Bantuan bot rangkaian Siluman\n\n"
    "▶️ RANGKAIAN\n"
    "/rangkaian — pilih rangkaian\n"
    "/rangkaian gas — langsung jalan gas\n"
    "/stop — berhenti di tengah\n"
    "/buatrangkaian <nama> — rangkaian baru\n"
    "/hapusrangkaian <nama> — hapus rangkaian sendiri\n"
    "/diagram <nama> — alur langkah\n\n"
    "✏️ LANGKAH\n"
    "/langkah gas — lihat isi\n"
    "/editlangkah gas — ganti isi\n"
    "/tambahlangkah gas <baris>\n"
    "/hapuslangkah gas <nomor>\n"
    "/kirimlangkah gas — kirim file ke Telegram\n"
    "Kirim file caption /terimalangkah — pasang file\n\n"
    "Isi langkah, satu baris satu perintah:\n"
    "• Nama tombol, contoh: Masuk\n"
    "• tunggu 10\n"
    "• tunggu teks Presence\n"
    "• tap 540 1845 / tap% 50 62\n"
    "• geser, tahan, doubletap, back, home, recent\n"
    "• ketik Halo\n"
    "• set nama = Masuk, lalu $nama\n"
    "• ulang 3: tunggu 1\n"
    "• kalau teks Presence: Absen\n\n"
    "🕐 JADWAL\n"
    "/jadwal — daftar jadwal\n"
    "/tambahjadwal 04:16 Moto g45 — tiap hari\n"
    "/tambahjadwal gas 04:16 Moto g45 — rangkaian gas\n"
    "/tambahjadwal 2026-12-15 04:16 Moto g45 — sekali\n"
    "/hapusjadwal <nomor>\n"
    "/jadwalmati, /jadwalnyala\n\n"
    "👤 PROFIL\n"
    "/profil — daftar profil + bendel\n"
    "/ganti <nama> — ganti profil\n"
    "/simpanuser — simpan login aktif ke bundle\n\n"
    "📱 HP\n"
    "/screenshot, /struktur, /pencet <nama>\n"
    "/tap x y, /tap% x y, /tandai, /ocr\n"
    "/ocrangka, /logangka, /kalibrasi\n"
    "/statushp — baterai, storage, RAM\n"
    "/matilayar — matikan layar sekarang\n"
    "/layarmati nyala|mati — mati sendiri habis rangkaian\n"
    "/pasangboot — nyala sendiri habis restart\n"
    "/delay — jeda screenshot\n\n"
    "🔄 UPDATE\n"
    "/versi — versi bot\n"
    "Tombol Update Online / /updateonline\n"
    "/rollback — balik versi sebelumnya\n\n"
    "Bot ini owner-only.")


def show_main_menu(tg, chat_id):
    """Menu utama /start: teks pendek + 7 tombol."""
    tg.send_message(chat_id, MENU,
                    reply_markup=main_menu_keyboard())
    tg.send_message(chat_id, "Pilih tombolnya bro:",
                    reply_markup=reply_menu_keyboard())


def show_control_menu(tg, chat_id):
    """Menu Kontrol Aplikasi saja, tanpa pilihan ganti device."""
    tg.send_message(chat_id, "Menu rangkaian:",
                    reply_markup=control_menu_keyboard())


def do_switch(tg, chat_id, profile):
    """Ganti profil + buka Worxspace + screenshot. Dipakai semua jalur."""
    if not aksi_lock.acquire(blocking=False):
        tg.send_message(chat_id, "Sabar bro, rangkaian/jadwal lagi jalan.")
        return
    try:
        _do_switch_isi(tg, chat_id, profile)
    finally:
        aksi_lock.release()


def _do_switch_isi(tg, chat_id, profile):
    if not switch_lock.acquire(blocking=False):
        tg.send_message(chat_id, "Sabar bro, ganti profil sebelumnya "
                                 "masih jalan.")
        return
    try:
        tg.send_message(chat_id, "Lagi ganti ke %s..."
                        % profile.get("name"))
        empty, count = switch_profile(profile)
        wake_screen()  # bangunkan layar sebelum buka + screenshot
        open_worxspace()
        time.sleep(get_screenshot_delay())
        note = ("Bendel kosong, login manual di Worxspace."
                if empty else "Bendel %d file sudah dicopy." % count)
        caption = "Ganti ke %s selesai. %s" % (profile.get("name"), note)
        try:
            tg.send_photo(chat_id, screenshot_bytes(), caption)
        except Exception as exc:  # screenshot gagal, ganti tetap selesai
            tg.send_message(chat_id, caption
                            + "\nScreenshot gagal: %s" % exc)
    finally:
        switch_lock.release()


def do_buka(tg, chat_id):
    """Buka Worxspace + screenshot, lalu menu kontrol lagi."""
    # Izinkan lagi semua izin dulu sebelum aplikasi dibuka, supaya
    # kamera/file/GPS tidak minta izin lagi. Gagal grant tidak
    # menggagalkan aksi, lihat grant_all_permissions().
    wake_screen()
    open_worxspace()  # izin otomatis diizinkan di dalamnya
    time.sleep(get_screenshot_delay())
    try:
        tg.send_photo(chat_id, screenshot_bytes(), "Worxspace dibuka.")
    except Exception as exc:
        tg.send_message(chat_id,
                        "Worxspace dibuka. Screenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def do_masuk(tg, chat_id):
    """Buka Worxspace, pencet Masuk login, screenshot, menu kontrol.

    Menu pilihan lama sesudah /masuk tetap dimatikan; yang tampil
    sesudahnya menu Kontrol Aplikasi.
    """
    tg.send_message(chat_id, "Lagi buka Worxspace, pencet tombol Masuk...")
    wake_screen()
    open_worxspace()  # izin otomatis diizinkan di dalamnya
    time.sleep(5)
    x, y, _width, _height = press_masuk()
    time.sleep(get_screenshot_delay())
    caption = "Tombol Masuk dipencet di (%d, %d). Ini hasilnya." % (x, y)
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:  # screenshot gagal, tap tetap sudah jalan
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def do_screenshot(tg, chat_id):
    """Screenshot layar HP, lalu menu kontrol lagi."""
    wake_screen()
    tg.send_photo(chat_id, screenshot_bytes(), "Screenshot layar HP.")
    show_control_menu(tg, chat_id)


def do_ocr(tg, chat_id, kata=None):
    """Baca tulisan layar pakai OCR, balas teksnya, menu kontrol lagi.

    kata kosong = kirim semua tulisan terbaca. Ada kata = lapor
    KETEMU/TIDAK + barisnya. Dipakai perintah /ocr dan tombol
    [OCR Baca Layar] di menu Kontrol Aplikasi.
    """
    tg.send_message(chat_id, "Lagi baca tulisan di layar...")
    wake_screen()
    try:
        teks = baca_tulisan_layar()
    except OcrError as exc:
        tg.send_message(chat_id, "OCR gagal: %s" % exc)
        show_control_menu(tg, chat_id)
        return
    tg.send_message(chat_id,
                    format_hasil_ocr(teks, kata) + OCR_KETERANGAN)
    show_control_menu(tg, chat_id)


def do_ocr_tunggu(tg, chat_id, kata):
    """Tunggu tulisan muncul (maks 30 detik), lapor ketemu/tidak."""
    tg.send_message(
        chat_id,
        'Lagi nunggu tulisan "%s" muncul di layar '
        "(maks 30 detik)..." % kata)
    wake_screen()
    try:
        ketemu = tunggu_tulisan(kata, timeout=30)
    except OcrError as exc:
        tg.send_message(chat_id, "OCR gagal: %s" % exc)
        show_control_menu(tg, chat_id)
        return
    if ketemu:
        tg.send_message(chat_id,
                        'Tulisan "%s" KETEMU, sudah muncul di layar.'
                        % kata)
    else:
        tg.send_message(
            chat_id,
            'Tulisan "%s" TIDAK muncul-muncul dalam 30 detik.' % kata)
    show_control_menu(tg, chat_id)


def do_struktur(tg, chat_id, kata=None):
    """Baca struktur layar, balas daftarnya, menu kontrol lagi.

    kata kosong = semua tombol/tulisan + titiknya. Ada kata =
    lapor KETEMU + titiknya / TIDAK + cuplikan daftar. Dipakai
    perintah /struktur dan tombol [Struktur Layar].
    """
    tg.send_message(chat_id, "Lagi baca struktur layar...")
    wake_screen()
    try:
        elemen = baca_struktur()
    except StrukturError as exc:
        tg.send_message(chat_id, "Baca struktur gagal: %s" % exc)
        show_control_menu(tg, chat_id)
        return
    tg.send_message(
        chat_id,
        format_hasil_struktur(elemen, kata) + STRUKTUR_KETERANGAN)
    show_control_menu(tg, chat_id)


def do_pencet(tg, chat_id, nama):
    """Pencet tombol pakai nama dari struktur, screenshot, menu lagi.

    Titiknya diambil dari struktur layar saat itu juga, bukan titik
    tetap. Nama tidak ketemu = balas jujur, tidak pencet apa-apa.
    """
    tg.send_message(chat_id, 'Lagi cari tombol "%s" di layar...' % nama)
    wake_screen()
    try:
        elemen = baca_struktur()
        ketemu = pencet_nama(nama, elemen)
    except StrukturError as exc:
        tg.send_message(chat_id, "Baca struktur gagal: %s" % exc)
        show_control_menu(tg, chat_id)
        return
    if ketemu is None:
        tg.send_message(
            chat_id,
            'Tombol "%s" TIDAK ketemu di layar, tidak ada yang '
            "dipencet.\n\n" % nama
            + format_hasil_struktur(elemen))
        show_control_menu(tg, chat_id)
        return
    x, y = ketemu["tengah"]
    time.sleep(get_screenshot_delay())
    caption = ('Tombol "%s" dipencet di (%d, %d). Ini hasilnya.'
               % (ketemu["tulisan"], x, y))
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:  # screenshot gagal, tap tetap sudah jalan
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def parse_tap_arg(arg):
    """Ubah arg /tap jadi (x, y), atau None kalau format salah.

    Contoh benar: /tap 540 1845. Angka harus 0-10000.
    """
    bagian = (arg or "").replace(",", " ").split()
    if len(bagian) != 2:
        return None
    try:
        x, y = int(bagian[0]), int(bagian[1])
    except ValueError:
        return None
    if not (0 <= x <= 10000 and 0 <= y <= 10000):
        return None
    return x, y


def do_tap(tg, chat_id, x, y):
    """Pencet titik bebas (x, y), screenshot, menu kontrol lagi.

    Buat tombol yang tidak ada tulisannya, jadi /pencet nama
    tidak bisa. Titiknya dari user, contoh /tap 540 1845.
    """
    tg.send_message(chat_id, "Lagi pencet titik (%d, %d)..." % (x, y))
    wake_screen()
    try:
        tap_screen(x, y)
    except Exception as exc:
        tg.send_message(chat_id, "Tap gagal: %s" % exc)
        show_control_menu(tg, chat_id)
        return
    time.sleep(get_screenshot_delay())
    caption = "Titik (%d, %d) dipencet. Ini hasilnya." % (x, y)
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


# --- Tandai layar: screenshot dikasih nomor di tiap tombol ----------
# Bot baca struktur (daftar tombol + titik dari sistem), foto layar,
# lalu gambar lingkaran + angka di titik tengah tiap elemen. User
# lihat fotonya, balas nomornya saja, bot pencet titik nomor itu.
# Gambar tanda pakai Pillow (pkg install python-pillow). Kalau
# Pillow belum ada, bot tetap kirim screenshot + daftar nomornya.

def elemen_tandai(elemen, maks=50):
    """Elemen yang ditandai: ada titiknya + bisa dipencet/bertulisan.

    Duplikat nama+titik yang sama cuma diambil sekali. Dibatasi
    maks elemen supaya tanda di gambar tidak terlalu ramai.
    """
    daftar = []
    terlihat = set()
    for e in elemen or []:
        tengah = e.get("tengah")
        if not tengah:
            continue
        if not (e.get("bisa_dipencet") or e.get("tulisan")):
            continue
        kunci = ((e.get("tulisan") or "").strip().lower(), tengah)
        if kunci in terlihat:
            continue
        terlihat.add(kunci)
        daftar.append(e)
        if len(daftar) >= maks:
            break
    return daftar


def format_daftar_tandai(daftar):
    """Daftar nomor + nama + titik buat dibalas ke Telegram."""
    baris = ["Balas nomornya saja, bot pencet tombol itu:"]
    for nomor, e in enumerate(daftar, 1):
        x, y = e["tengah"]
        nama = e.get("tulisan") or "(tanpa tulisan)"
        baris.append("%d. %s titik %d,%d" % (nomor, nama, x, y))
    return potong_teks_ocr("\n".join(baris))


def gambar_tanda_screenshot(data, daftar):
    """Gambar lingkaran + angka di screenshot. None kalau Pillow absen.

    Lingkaran merah garis putih di titik tengah tiap elemen, angka
    nomornya di tengah lingkaran. Hasilnya bytes PNG.
    """
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None
    gambar = Image.open(io.BytesIO(data)).convert("RGB")
    lebar, _tinggi = gambar.size
    jari = max(26, lebar // 30)
    lukis = ImageDraw.Draw(gambar)
    try:
        font = ImageFont.truetype(
            "DejaVuSans-Bold.ttf", int(jari * 1.1))
    except Exception:
        try:
            font = ImageFont.load_default(size=int(jari * 1.1))
        except Exception:
            font = ImageFont.load_default()
    for nomor, e in enumerate(daftar, 1):
        x, y = e["tengah"]
        lukis.ellipse([x - jari, y - jari, x + jari, y + jari],
                      fill=(220, 30, 30), outline=(255, 255, 255),
                      width=max(3, jari // 10))
        teks = str(nomor)
        try:
            kotak = lukis.textbbox((0, 0), teks, font=font)
            tw, th = kotak[2] - kotak[0], kotak[3] - kotak[1]
            lukis.text((x - tw / 2 - kotak[0], y - th / 2 - kotak[1]),
                       teks, fill=(255, 255, 255), font=font)
        except Exception:
            lukis.text((x - jari // 3, y - jari // 3), teks,
                       fill=(255, 255, 255), font=font)
    hasil = io.BytesIO()
    gambar.save(hasil, format="PNG")
    return hasil.getvalue()


def do_tandai(tg, chat_id):
    """Foto layar ditandai nomor, simpan daftarnya, tunggu balasan.

    User balas nomor saja -> do_tandai_pilih() pencet titiknya.
    """
    tg.send_message(chat_id, "Lagi tandai tombol di layar...")
    wake_screen()
    try:
        daftar = elemen_tandai(baca_struktur())
    except StrukturError as exc:
        tg.send_message(chat_id, "Baca struktur gagal: %s" % exc)
        show_control_menu(tg, chat_id)
        return
    if not daftar:
        tg.send_message(
            chat_id,
            "Tidak ada tombol yang bisa ditandai bro, struktur "
            "layarnya kosong. Coba /ocr buat baca tulisannya.")
        show_control_menu(tg, chat_id)
        return
    try:
        foto = screenshot_bytes()
    except Exception as exc:
        tg.send_message(chat_id, "Screenshot gagal: %s" % exc)
        show_control_menu(tg, chat_id)
        return
    # Daftar ini yang dipakai kalau user balas nomor. Daftar profil
    # /ganti dibersihkan supaya balas angka tidak salah arti.
    last_tandai[chat_id] = daftar
    last_choices.pop(chat_id, None)
    bertanda = gambar_tanda_screenshot(foto, daftar)
    if bertanda is None:
        tg.send_photo(chat_id, foto,
                      "Screenshot layar (belum ditandai).")
        tg.send_message(
            chat_id,
            "Pillow belum terinstall bro, jadi gambarnya belum "
            "bisa ditandai nomor. Install sekali di Termux:\n"
            "pkg install python-pillow\n"
            "Sementara pakai daftar ini, balas nomornya saja "
            "tetap bisa:\n\n" + format_daftar_tandai(daftar))
    else:
        tg.send_photo(
            chat_id, bertanda,
            "Tombol di layar ditandai nomor. Balas nomornya "
            "saja, bot pencet tombol itu.")
        tg.send_message(chat_id, format_daftar_tandai(daftar))
    show_control_menu(tg, chat_id)


def do_tandai_pilih(tg, chat_id, nomor):
    """Balas nomor dari /tandai: pencet titik nomor itu.

    Nomor di luar daftar = balas jujur, tidak pencet apa-apa,
    daftar tetap disimpan biar bisa coba nomor lain.
    """
    daftar = last_tandai.get(chat_id) or []
    if nomor < 1 or nomor > len(daftar):
        tg.send_message(
            chat_id,
            "Nomor %d di luar daftar tanda (1-%d). Kirim "
            "/tandai buat lihat tandanya lagi."
            % (nomor, len(daftar)))
        return
    e = daftar[nomor - 1]
    x, y = e["tengah"]
    nama = e.get("tulisan") or "(tanpa tulisan)"
    # Layar berubah sesudah dipencet, daftar tanda lama dibuang
    # supaya nomor yang sama tidak kepencet dua kali tanpa sadar.
    last_tandai.pop(chat_id, None)
    tg.send_message(chat_id, 'Lagi pencet nomor %d "%s" di (%d, %d)...'
                    % (nomor, nama, x, y))
    wake_screen()
    try:
        tap_screen(x, y)
    except Exception as exc:
        tg.send_message(chat_id, "Tap gagal: %s" % exc)
        show_control_menu(tg, chat_id)
        return
    time.sleep(get_screenshot_delay())
    caption = ('Nomor %d "%s" dipencet di (%d, %d). Ini hasilnya.'
               % (nomor, nama, x, y))
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)



# --- Rangkaian: pencet tombol berurutan dari langkah-*.txt ------
# Ada 3 rangkaian: masuk, gas, turu. Langkahnya ada di file
# langkah-masuk.txt / langkah-gas.txt / langkah-turu.txt di
# folder bot, diedit user sendiri pakai MT Manager. Di sini
# cuma mesinnya: baca file rangkaian yang dipilih,
# tunggu tombol muncul + sudah bisa dipencet (enabled, tidak
# abu-abu), pencet, lanjut. Nama tidak ketemu = berhenti, tidak
# nebak titik. Tidak ada tombol menu baru buat ini, menu tetap
# yang sudah ada.

# Isi contoh file langkah yang dibuat bot kalau belum ada.
# Contoh ini cuma masuk ke file BARU; file langkah user yang
# sudah ada tidak pernah ditimpa, jadi contoh format baru di
# komentar bawah ini tidak mengubah langkah lama user.
def langkah_contoh(nama_rangkaian):
    return (
        "# Langkah rangkaian %s, satu baris satu perintah.\n"
        "# Nama tombol = bot pencet tombol itu (tunggu sampai aktif).\n"
        "# tunggu <detik> = bot diam menunggu, contoh: tunggu 10\n"
        "# tunggu teks <tulisan> = nunggu tulisan muncul di layar,\n"
        "# contoh: tunggu teks Presence. Kalimatnya panjang? Ambil\n"
        "# 1 kata khasnya saja, contoh: tunggu teks okee\n"
        "# tunggu teks <x> <y> <kata> = nunggu kata di sekitar titik,\n"
        "# contoh: tunggu teks 540 1845 Presence\n"
        "# (tunggu text pakai x juga boleh, sama saja)\n"
        "# tap <x> <y> = klik titik itu, contoh: tap 540 1845\n"
        "# ketik <teks> = nulis di kolom teks, contoh: ketik Halo\n"
        "# geser <x1> <y1> <x2> <y2> [durasi_ms] = geser layar,\n"
        "# contoh: geser 540 1800 540 600 300 (swipe juga boleh)\n"
        "# tahan <x> <y> [durasi_ms] = tekan lama titik itu,\n"
        "# contoh: tahan 540 1200 800 (longpress juga boleh)\n"
        "# doubletap <x> <y> = tap dua kali, contoh: doubletap 540 1200\n"
        "# (tap2 / 2tap juga boleh)\n"
        "# back / kembali, home / beranda, recent / terbaru =\n"
        "# tombol sistem Android\n"
        "# Titik persen layar (0-100, aman beda HP):\n"
        "# tap%% 50 62, geser%% 50 80 50 30, tahan%% 50 62,\n"
        "# doubletap%% 50 62\n"
        "# Baris diawali # dan baris kosong diabaikan.\n"
        "Masuk\n"
        "Presence\n" % nama_rangkaian)


LANGKAH_CONTOH = langkah_contoh(RANGKAIAN_DEFAULT)

# Nama rangkaian yang tidak boleh dipakai: kata perintah/batal
# biar tidak ambigu pas user ketik nama rangkaian di Telegram.
RANGKAIAN_TERLARANG = frozenset((
    "batal", "menu", "stop", "berhenti", "rangkaian", "jadwal",
    "tambahjadwal", "hapusjadwal", "langkah", "editlangkah",
    "tambahlangkah", "hapuslangkah", "buatrangkaian",
    "hapusrangkaian", "kirimlangkah", "terimalangkah",
    "diagram", "statushp", "rollback", "layarmati",
    "matilayar", "matikanlayar", "layaroff",
    "ocrangka", "logangka", "pasangboot", "kalibrasi",
    "simpanuser",
    "versi",
    "start", "bantuan", "help", "update", "updateonline",
))


def nama_rangkaian_valid(nama):
    """Nama rangkaian formatnya valid -> nama rapi, selain itu None.

    Cuma huruf kecil/angka/-/_ , diawali huruf/angka, maks 32.
    Slash, titik, spasi, ../ ditolak, jadi nama tidak bisa
    keluar dari folder bot (path traversal).
    """
    teks = str(nama or "").strip().lower()
    if not teks or len(teks) > 32:
        return None
    if teks in RANGKAIAN_TERLARANG:
        return None
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", teks):
        return None
    return teks


def normalisasi_rangkaian(nama):
    """Nama rangkaian -> nama rapi, atau None kalau format salah.

    Kosong/None = rangkaian default masuk (jadwal lama yang
    belum menyimpan pilihan rangkaian dianggap masuk).
    Ini cuma cek FORMAT nama; rangkaian beneran ada atau tidak
    dicek rangkaian_ada() (bawaan selalu ada, nama sendiri
    harus ada file langkah-<nama>.txt-nya).
    """
    teks = str(nama or "").strip().lower()
    if not teks:
        return RANGKAIAN_DEFAULT
    return nama_rangkaian_valid(teks)


def path_langkah(nama_rangkaian=RANGKAIAN_DEFAULT):
    nama = normalisasi_rangkaian(nama_rangkaian)
    if nama is None:
        raise ValueError(
            "nama rangkaian tidak valid: %s (huruf/angka/-/_ "
            "saja, maks 32, tanpa spasi/slash)" % nama_rangkaian)
    return os.path.join(BASE_DIR, "langkah-%s.txt" % nama)


def rangkaian_ada(nama):
    """True kalau rangkaian itu ada: bawaan, atau file-nya ada."""
    nama = normalisasi_rangkaian(nama)
    if nama is None:
        return False
    if nama in RANGKAIAN_BAWAAN:
        return True
    return os.path.exists(path_langkah(nama))


def daftar_rangkaian():
    """Semua nama rangkaian: masuk, gas, turu, lalu nama lain A-Z.

    Nama lain ditemukan dari file langkah-<nama>.txt di folder
    bot. File dengan nama tidak valid diabaikan.
    """
    hasil = list(RANGKAIAN_BAWAAN)
    lain = []
    try:
        nama_file = os.listdir(BASE_DIR)
    except OSError:
        nama_file = []
    for fn in nama_file:
        cocok = re.fullmatch(r"langkah-(.+)\.txt", fn)
        if not cocok:
            continue
        nama = nama_rangkaian_valid(cocok.group(1))
        if nama and nama not in hasil and nama not in lain:
            lain.append(nama)
    return hasil + sorted(lain)


def pastikan_file_langkah(nama_rangkaian=None):
    """Buatkan file langkah bawaan yang belum ada. Daftar path.

    nama_rangkaian None = ketiganya (masuk, gas, turu).
    File yang sudah ada TIDAK pernah ditimpa, jadi editan user
    aman dari update bot. Khusus masuk: kalau langkah.txt lama
    ada dan langkah-masuk.txt belum ada, isi lama disalin utuh
    jadi langkah-masuk.txt (migrasi sekali, file lama dibiarkan).
    Rangkaian nama sendiri yang file-nya belum ada = ValueError
    (bikin dulu pakai /buatrangkaian), bot tidak diam-diam
    membuatkan lalu menjalankannya.
    """
    if nama_rangkaian is None:
        nama_list = list(RANGKAIAN_BAWAAN)
    else:
        nama = normalisasi_rangkaian(nama_rangkaian)
        if nama is None:
            raise ValueError(
                "nama rangkaian tidak valid: %s (huruf/angka/-/_ "
                "saja, maks 32, tanpa spasi/slash)"
                % nama_rangkaian)
        if nama not in RANGKAIAN_BAWAAN and \
                not os.path.exists(path_langkah(nama)):
            raise ValueError(
                "rangkaian %s tidak ada, bikin dulu pakai "
                "/buatrangkaian %s" % (nama, nama))
        nama_list = [nama]
    hasil = []
    for nama in nama_list:
        path = path_langkah(nama)
        if not os.path.exists(path):
            lama = os.path.join(BASE_DIR, "langkah.txt")
            if nama == RANGKAIAN_DEFAULT and os.path.exists(lama):
                with open(lama, "r", encoding="utf-8",
                          errors="replace") as fh:
                    isi = fh.read()
            else:
                isi = langkah_contoh(nama)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(isi)
        hasil.append(path)
    return hasil


def buat_rangkaian(nama):
    """Bikin rangkaian nama sendiri. Kembalikan (ok, pesan).

    File contoh dibuat cuma kalau belum ada; yang sudah ada
    tidak ditimpa.
    """
    rapi = nama_rangkaian_valid(nama)
    if rapi is None:
        return False, (
            "Nama rangkaian \"%s\" tidak bisa bro. Pakai "
            "huruf/angka/-/_ saja, maks 32, tanpa spasi/slash, "
            "contoh: /buatrangkaian pagi" % str(nama or "").strip())
    path = path_langkah(rapi)
    if os.path.exists(path):
        return False, ("Rangkaian %s sudah ada bro, file-nya "
                       "langkah-%s.txt. Lihat isinya: /langkah %s"
                       % (rapi, rapi, rapi))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(langkah_contoh(rapi))
    return True, ("✅ Rangkaian %s dibuat bro (langkah-%s.txt, "
                  "isi contoh Masuk/Presence). Edit dari "
                  "Telegram: /editlangkah %s, jalanin: "
                  "/rangkaian %s" % (rapi, rapi, rapi, rapi))


def jadwal_pakai_rangkaian(nama):
    """True kalau ada jadwal tersimpan yang pakai rangkaian ini."""
    try:
        with open(JADWAL_USER_PATH, "r", encoding="utf-8",
                  errors="replace") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return False
    daftar = data if isinstance(data, list) else \
        data.get("jadwal") or []
    for item in daftar:
        if isinstance(item, dict) and \
                normalisasi_rangkaian(item.get("rangkaian")) == nama:
            return True
    return False


def hapus_rangkaian(nama):
    """Hapus rangkaian nama sendiri. Kembalikan (ok, pesan).

    Rangkaian bawaan masuk/gas/turu tidak bisa dihapus.
    Jadwal yang masih memakai rangkaian ini bikin ditolak,
    biar jadwal tidak jalan ke rangkaian yang sudah hilang.
    File langkah-<nama>.txt dan .bak-nya dihapus.
    """
    rapi = nama_rangkaian_valid(nama)
    if rapi is None:
        return False, (
            "Nama rangkaian \"%s\" tidak valid bro. "
            "Contoh: /hapusrangkaian tesbatch"
            % str(nama or "").strip())
    if rapi in RANGKAIAN_BAWAAN:
        return False, (
            "Rangkaian %s itu bawaan bro, tidak bisa dihapus. "
            "Isinya saja yang bisa diganti: /editlangkah %s"
            % (rapi, rapi))
    path = path_langkah(rapi)
    if not os.path.exists(path):
        return False, (
            "Rangkaian %s tidak ada bro. Daftar rangkaian: %s"
            % (rapi, ", ".join(daftar_rangkaian())))
    if jadwal_pakai_rangkaian(rapi):
        return False, (
            "Rangkaian %s masih dipakai jadwal bro, hapus "
            "jadwalnya dulu pakai /hapusjadwal, baru "
            "/hapusrangkaian %s." % (rapi, rapi))
    os.remove(path)
    bak = path + ".bak"
    if os.path.exists(bak):
        os.remove(bak)
    return True, (
        "\U0001F5D1\uFE0F Rangkaian %s dihapus bro "
        "(langkah-%s.txt). Daftar sekarang: %s"
        % (rapi, rapi, ", ".join(daftar_rangkaian())))


def baca_langkah(nama_rangkaian=RANGKAIAN_DEFAULT, path=None):
    """Baca file langkah satu rangkaian. Daftar baris perintahnya.

    File bawaan belum ada = bot buatkan contohnya dulu
    (langkah.txt lama disalin jadi langkah-masuk.txt), lalu
    baca isinya. Rangkaian nama sendiri belum ada = ValueError.
    File sudah ada = isinya dipakai apa adanya, TIDAK pernah
    ditimpa bot. Baris kosong dan diawali # diabaikan.
    path eksplisit cuma buat tes / pemakaian lama: kalau
    argumen pertama kelihatan seperti path file, dipakai
    sebagai path langsung.
    """
    if path is None and nama_rangkaian and \
            (os.sep in str(nama_rangkaian)
             or str(nama_rangkaian).endswith(".txt")):
        path = str(nama_rangkaian)
    if path is None:
        path = pastikan_file_langkah(nama_rangkaian)[0]
    elif not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(LANGKAH_CONTOH)
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        baris = fh.read().splitlines()
    return [b.strip() for b in baris
            if b.strip() and not b.strip().startswith("#")]


def pilihan_rangkaian_keyboard(awalan="rangkaian"):
    """Tombol pilih rangkaian: bawaan dulu, lalu nama sendiri.

    Disusun maks 3 tombol per baris biar tidak rame. Ini bukan
    tombol menu utama baru, cuma pilihan sesudah tombol
    ▶️ Jalan Rangkaian / ➕ Tambah Jadwal dipencet.
    """
    rows = []
    nama_list = daftar_rangkaian()
    for i in range(0, len(nama_list), 3):
        rows.append([{"text": "▶️ " + nama,
                      "callback_data": awalan + ":" + nama}
                     for nama in nama_list[i:i + 3]])
    rows.append([{"text": "❌ Batal",
                  "callback_data": "aksi:batalrangkaian"}])
    return {"inline_keyboard": rows}


def tampilkan_pilihan_rangkaian(tg, chat_id):
    """Tombol ▶️ Jalan Rangkaian: tanya dulu rangkaiannya."""
    try:
        pastikan_file_langkah()
    except OSError:
        pass  # gagal buat contoh dilaporkan pas rangkaian jalan
    tg.send_message(
        chat_id,
        "▶️ Rangkaian yang mana bro? Pencet tombolnya: %s.\n"
        "Langkahnya di langkah-<nama>.txt di folder bot. "
        "Lihat/edit dari Telegram: /langkah <nama>."
        % ", ".join(daftar_rangkaian()),
        reply_markup=pilihan_rangkaian_keyboard("rangkaian"))


# --- Edit langkah dari Telegram -------------------------------------
# Nomor di /langkah = nomor perintah AKTIF (komentar dan baris
# kosong tidak dihitung), nomor yang sama dipakai
# /hapuslangkah. Simpan selalu atomik + backup .bak dulu.

CONTOH_BARIS_BENAR = (
    "Masuk | tunggu 10 | tunggu teks Presence | "
    "tunggu teks 540 1845 Presence | tap 540 1845 | "
    "tap% 50 62 | ketik Halo semua | geser 540 1800 540 600 | "
    "geser% 50 80 50 30 | tahan 540 1200 | doubletap 540 1200 | "
    "back | home | recent")


def validasi_baris_langkah(baris_list):
    """Cek daftar baris aktif. (ok, pesan_salah).

    Baris perintah yang formatnya salah ditolak dengan menyebut
    baris persisnya + contoh bentuk yang benar. Baris selain
    perintah dikenal dianggap nama tombol.
    """
    for baris in baris_list:
        jenis, _nilai = parse_langkah(baris)
        if jenis == "salah":
            return False, (
                "Baris \"%s\" formatnya salah bro, file tidak "
                "diubah. Contoh bentuk yang benar: %s"
                % (baris, CONTOH_BARIS_BENAR))
    return True, ""


def format_langkah_bernomor(nama):
    """Isi langkah satu rangkaian, bernomor perintah aktif."""
    langkah = baca_langkah(nama)
    if not langkah:
        return ("Langkah %s (langkah-%s.txt) masih kosong bro.\n"
                "Tambah: /tambahlangkah %s Masuk, atau ganti "
                "isi: /editlangkah %s" % (nama, nama, nama, nama))
    baris = ["Langkah %s (langkah-%s.txt), %d perintah:"
             % (nama, nama, len(langkah))]
    for i, isi in enumerate(langkah, 1):
        baris.append("%d. %s" % (i, isi))
    baris.append("Nomor ini yang dipakai /hapuslangkah %s "
                 "<nomor>. Tambah: /tambahlangkah %s <baris>. "
                 "Ganti isi: /editlangkah %s."
                 % (nama, nama, nama))
    return "\n".join(baris)


def _tulis_langkah_atomik(nama, teks):
    """Tulis file langkah atomik, backup isi lama ke .bak dulu."""
    path = path_langkah(nama)
    if os.path.exists(path):
        shutil.copyfile(path, path + ".bak")
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        fh.write(teks)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, path)
    return path


def simpan_isi_langkah(nama, teks):
    """Ganti seluruh isi langkah dari teks kiriman user. (ok, pesan)"""
    rapi = normalisasi_rangkaian(nama)
    if rapi is None or not rangkaian_ada(rapi):
        return False, ("Rangkaian %s tidak ada bro. Yang ada: %s"
                       % (nama, ", ".join(daftar_rangkaian())))
    isi = str(teks or "").replace("\r\n", "\n").strip("\n")
    aktif = [b.strip() for b in isi.splitlines()
             if b.strip() and not b.strip().startswith("#")]
    if not aktif:
        return False, ("Isinya kosong bro, file tidak diubah. "
                       "Kirim minimal satu baris perintah, atau "
                       "ketik batal.")
    ok, pesan = validasi_baris_langkah(aktif)
    if not ok:
        return False, pesan
    _tulis_langkah_atomik(rapi, isi.rstrip() + "\n")
    return True, ("✅ Langkah %s disimpan bro, isi lama "
                  "dibackup jadi langkah-%s.txt.bak.\n\n%s"
                  % (rapi, rapi, format_langkah_bernomor(rapi)))


def tambah_baris_langkah(nama, baris_baru):
    """Tambah satu baris perintah di akhir file. (ok, pesan)"""
    rapi = normalisasi_rangkaian(nama)
    if rapi is None or not rangkaian_ada(rapi):
        return False, ("Rangkaian %s tidak ada bro. Yang ada: %s"
                       % (nama, ", ".join(daftar_rangkaian())))
    baris_baru = str(baris_baru or "").strip()
    if not baris_baru:
        return False, ("Barisnya kosong bro. Contoh: "
                       "/tambahlangkah %s tunggu 10" % rapi)
    ok, pesan = validasi_baris_langkah([baris_baru])
    if not ok:
        return False, pesan
    path = pastikan_file_langkah(rapi)[0]
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        isi = fh.read()
    if isi and not isi.endswith("\n"):
        isi += "\n"
    _tulis_langkah_atomik(rapi, isi + baris_baru + "\n")
    return True, ("✅ Baris ditambah ke langkah %s bro.\n\n%s"
                  % (rapi, format_langkah_bernomor(rapi)))


def hapus_baris_langkah(nama, nomor):
    """Hapus perintah aktif nomor itu. Komentar tetap utuh."""
    rapi = normalisasi_rangkaian(nama)
    if rapi is None or not rangkaian_ada(rapi):
        return False, ("Rangkaian %s tidak ada bro. Yang ada: %s"
                       % (nama, ", ".join(daftar_rangkaian())))
    path = pastikan_file_langkah(rapi)[0]
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        mentah = fh.read().splitlines()
    aktif_idx = [i for i, b in enumerate(mentah)
                 if b.strip() and not b.strip().startswith("#")]
    if nomor is None or nomor < 1 or nomor > len(aktif_idx):
        return False, ("Nomor %s tidak ada bro, langkah %s ada "
                       "%d perintah. Lihat nomornya: /langkah %s"
                       % (nomor, rapi, len(aktif_idx), rapi))
    terhapus = mentah[aktif_idx[nomor - 1]].strip()
    del mentah[aktif_idx[nomor - 1]]
    _tulis_langkah_atomik(
        rapi, ("\n".join(mentah).rstrip() + "\n") if mentah else "")
    return True, ("🗑️ Baris %d \"%s\" dihapus dari langkah %s "
                  "bro.\n\n%s" % (nomor, terhapus, rapi,
                                  format_langkah_bernomor(rapi)))


def do_langkah(tg, chat_id, arg):
    """/langkah [nama]: daftar rangkaian, atau isi bernomor."""
    nama_teks = str(arg or "").strip()
    if not nama_teks:
        tg.send_message(
            chat_id,
            "Rangkaian yang ada bro: %s.\n"
            "Lihat isi: /langkah gas. Edit: /editlangkah gas. "
            "Baru: /buatrangkaian <nama>."
            % ", ".join(daftar_rangkaian()),
            reply_markup=main_menu_keyboard())
        return
    nama = normalisasi_rangkaian(nama_teks)
    if nama is None or not rangkaian_ada(nama):
        tg.send_message(
            chat_id,
            "Rangkaian %s tidak ada bro. Yang ada: %s. Bikin "
            "baru: /buatrangkaian <nama>."
            % (nama_teks, ", ".join(daftar_rangkaian())),
            reply_markup=main_menu_keyboard())
        return
    try:
        teks = format_langkah_bernomor(nama)
    except (OSError, ValueError) as exc:
        teks = "Baca langkah %s gagal: %s" % (nama, exc)
    tg.send_message(chat_id, teks,
                    reply_markup=main_menu_keyboard())


def do_editlangkah_mulai(tg, chat_id, arg):
    """/editlangkah <nama>: bot nunggu isi baru banyak baris."""
    nama_teks = str(arg or "").strip()
    nama = normalisasi_rangkaian(nama_teks)
    if not nama_teks or nama is None or not rangkaian_ada(nama):
        tg.send_message(
            chat_id,
            "Formatnya /editlangkah <nama> bro, contoh "
            "/editlangkah gas. Rangkaian yang ada: %s"
            % ", ".join(daftar_rangkaian()),
            reply_markup=main_menu_keyboard())
        return
    # Satu proses pending saja biar tidak ambigu.
    pending_tambah_jadwal.pop(chat_id, None)
    pending_edit_langkah[chat_id] = {"nama": nama}
    try:
        isi_sekarang = format_langkah_bernomor(nama)
    except (OSError, ValueError):
        isi_sekarang = ""
    tg.send_message(
        chat_id,
        "✏️ Edit langkah %s bro.\n%s\n\n"
        "Kirim isi BARU-nya sebagai satu pesan banyak baris, "
        "satu baris satu perintah. Contoh:\n"
        "Masuk\ntunggu 10\ntunggu teks Presence\nPresence\n"
        "Batal: ketik batal. Isi lama dibackup .bak."
        % (nama, isi_sekarang))


def handle_pending_edit_langkah(tg, chat_id, text):
    """Pesan isi langkah baru sesudah /editlangkah. True=ditangani."""
    pending = pending_edit_langkah.get(chat_id)
    if not pending:
        return False
    teks = str(text or "")
    if teks.strip().lower() in ("batal", "/batal"):
        pending_edit_langkah.pop(chat_id, None)
        tg.send_message(chat_id, "Oke bro, edit langkah dibatalkan, "
                                 "file tidak berubah.",
                        reply_markup=main_menu_keyboard())
        return True
    if teks.strip().startswith("/"):
        # Perintah lain: batalkan edit, perintah tetap jalan.
        pending_edit_langkah.pop(chat_id, None)
        return False
    ok, pesan = simpan_isi_langkah(pending.get("nama"), teks)
    if ok:
        pending_edit_langkah.pop(chat_id, None)
    else:
        pesan += ("\nKirim ulang isi yang benar, atau ketik "
                  "batal.")
    tg.send_message(chat_id, pesan,
                    reply_markup=main_menu_keyboard())
    return True


def do_tambahlangkah(tg, chat_id, arg):
    """/tambahlangkah <nama> <baris...>: tambah satu baris."""
    bagian = str(arg or "").strip().split(None, 1)
    if len(bagian) < 2:
        tg.send_message(
            chat_id,
            "Formatnya /tambahlangkah <nama> <baris> bro, "
            "contoh: /tambahlangkah gas tunggu 10",
            reply_markup=main_menu_keyboard())
        return
    _ok, pesan = tambah_baris_langkah(bagian[0], bagian[1])
    tg.send_message(chat_id, pesan,
                    reply_markup=main_menu_keyboard())


def do_hapuslangkah(tg, chat_id, arg):
    """/hapuslangkah <nama> <nomor>: hapus perintah aktif itu."""
    bagian = str(arg or "").strip().split()
    if len(bagian) != 2 or parse_number_choice(bagian[1]) is None:
        tg.send_message(
            chat_id,
            "Formatnya /hapuslangkah <nama> <nomor> bro, "
            "contoh: /hapuslangkah gas 2. Nomornya lihat di "
            "/langkah gas.",
            reply_markup=main_menu_keyboard())
        return
    _ok, pesan = hapus_baris_langkah(
        bagian[0], parse_number_choice(bagian[1]))
    tg.send_message(chat_id, pesan,
                    reply_markup=main_menu_keyboard())


def do_buatrangkaian(tg, chat_id, arg):
    """/buatrangkaian <nama>: rangkaian nama sendiri baru."""
    nama = str(arg or "").strip()
    if not nama or len(nama.split()) != 1:
        tg.send_message(
            chat_id,
            "Formatnya /buatrangkaian <nama> bro, satu kata "
            "huruf/angka/-/_ saja, contoh: /buatrangkaian pagi",
            reply_markup=main_menu_keyboard())
        return
    try:
        _ok, pesan = buat_rangkaian(nama)
    except OSError as exc:
        pesan = "Bikin rangkaian %s gagal: %s" % (nama, exc)
    tg.send_message(chat_id, pesan,
                    reply_markup=main_menu_keyboard())


def do_hapusrangkaian(tg, chat_id, arg):
    """/hapusrangkaian <nama>: tanya konfirmasi dulu."""
    nama = str(arg or "").strip()
    if not nama or len(nama.split()) != 1:
        tg.send_message(
            chat_id,
            "Formatnya /hapusrangkaian <nama> bro, contoh: "
            "/hapusrangkaian tesbatch. Daftar rangkaian: %s"
            % ", ".join(daftar_rangkaian()),
            reply_markup=main_menu_keyboard())
        return
    rapi = nama_rangkaian_valid(nama)
    if rapi is None or rapi in RANGKAIAN_BAWAAN or \
            not rangkaian_ada(rapi):
        _ok, pesan = hapus_rangkaian(nama)
        tg.send_message(chat_id, pesan,
                        reply_markup=main_menu_keyboard())
        return
    keyboard = {"inline_keyboard": [[
        {"text": "\U0001F5D1\uFE0F Ya, hapus " + rapi,
         "callback_data": "hapusrangkaian:" + rapi},
        {"text": "\u274C Batal",
         "callback_data": "aksi:batalrangkaian"},
    ]]}
    tg.send_message(
        chat_id,
        "Yakin hapus rangkaian %s bro? File langkah-%s.txt "
        "hilang permanen." % (rapi, rapi),
        reply_markup=keyboard)


def do_kirimlangkah(tg, chat_id, arg):
    """/kirimlangkah <nama>: kirim file langkah ke Telegram."""
    nama = str(arg or "").strip()
    rapi = nama_rangkaian_valid(nama) if nama else None
    if rapi is None or not rangkaian_ada(rapi):
        tg.send_message(
            chat_id,
            "Formatnya /kirimlangkah <nama> bro, contoh: "
            "/kirimlangkah gas. Daftar rangkaian: %s"
            % ", ".join(daftar_rangkaian()),
            reply_markup=main_menu_keyboard())
        return
    pastikan_file_langkah(rapi)
    with open(path_langkah(rapi), "rb") as fh:
        data = fh.read()
    tg.send_document(
        chat_id, "langkah-%s.txt" % rapi, data,
        caption="File langkah rangkaian %s bro. Edit lalu "
                "kirim balik caption /terimalangkah buat "
                "pasang." % rapi)


def handle_terimalangkah_document(tg, chat_id, document):
    """File langkah-<nama>.txt caption /terimalangkah: pasang.

    Nama file menentukan rangkaian. File lama disimpan .bak.
    Isi wajib teks UTF-8, maks 64 KB, minimal satu baris
    perintah aktif. Rangkaian baru langsung dibuatkan.
    """
    file_name = os.path.basename(
        str(document.get("file_name") or ""))
    cocok = re.fullmatch(r"langkah-(.+)\.txt", file_name)
    rapi = nama_rangkaian_valid(cocok.group(1)) if cocok else None
    if rapi is None:
        tg.send_message(
            chat_id,
            "Terima langkah gagal bro: nama file harus "
            "langkah-<nama>.txt, contoh langkah-gas.txt. "
            "Tidak ada yang diganti.")
        return False
    if (document.get("file_size") or 0) > 64 * 1024:
        tg.send_message(chat_id, "Terima langkah gagal: file "
                                 "terlalu besar. Tidak ada "
                                 "yang diganti.")
        return False
    data = tg.download_file(document["file_id"], 64 * 1024)
    try:
        teks = data.decode("utf-8")
    except UnicodeDecodeError:
        tg.send_message(chat_id, "Terima langkah gagal: isi "
                                 "bukan teks. Tidak ada yang "
                                 "diganti.")
        return False
    aktif = [b for b in teks.splitlines()
             if b.strip() and not b.strip().startswith("#")]
    if not aktif:
        tg.send_message(chat_id, "Terima langkah gagal: file "
                                 "tidak ada perintah aktif. "
                                 "Tidak ada yang diganti.")
        return False
    path = path_langkah(rapi)
    if os.path.exists(path):
        with open(path, "rb") as fh:
            lama = fh.read()
        with open(path + ".bak", "wb") as fh:
            fh.write(lama)
    tmp = path + ".new"
    with open(tmp, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    tg.send_message(
        chat_id,
        "✅ Langkah %s terpasang bro, %d perintah aktif. "
        "File lama disimpan langkah-%s.txt.bak. Cek: "
        "/langkah %s" % (rapi, len(aktif), rapi, rapi),
        reply_markup=main_menu_keyboard())
    return True


def diagram_langkah(nama):
    """Alur langkah satu rangkaian jadi teks diagram."""
    rapi = nama_rangkaian_valid(nama)
    if rapi is None or not rangkaian_ada(rapi):
        return None
    baris_list = baca_langkah(rapi)
    hasil = ["🧭 Diagram rangkaian %s" % rapi, "MULAI",
             "  │", "  ▼ buka Worxspace"]
    for nomor, baris in enumerate(baris_list, 1):
        jenis, _nilai = parse_langkah(baris)
        hasil.append("  │")
        hasil.append("  ▼ %d. [%s] %s" % (nomor, jenis, baris))
    hasil += ["  │", "  ▼ screenshot + laporan akhir",
              "SELESAI"]
    return "\n".join(hasil)


def do_diagram(tg, chat_id, arg):
    """/diagram <nama>: alur langkah rangkaian itu."""
    nama = str(arg or "").strip() or RANGKAIAN_DEFAULT
    teks = diagram_langkah(nama)
    if teks is None:
        tg.send_message(
            chat_id,
            "Formatnya /diagram <nama> bro, contoh: "
            "/diagram gas. Daftar rangkaian: %s"
            % ", ".join(daftar_rangkaian()),
            reply_markup=main_menu_keyboard())
        return
    tg.send_message(chat_id, teks,
                    reply_markup=main_menu_keyboard())


def _gb(byte):
    return "%.1f GB" % (byte / 1024 ** 3)


def status_hp():
    """Baterai, storage, RAM, uptime HP jadi teks."""
    baris = ["📱 Status HP"]
    rc, out, _err = run_su("dumpsys battery")
    if rc == 0:
        level = re.search(r"level: ([0-9]+)", out)
        status = re.search(r"status: ([0-9]+)", out)
        suhu = re.search(r"temperature: ([0-9]+)", out)
        if level:
            isi = "🔋 Baterai %s%%" % level.group(1)
            if status and status.group(1) == "2":
                isi += " (lagi dicas)"
            if suhu:
                isi += ", suhu %.1f°C" % (int(suhu.group(1)) / 10)
            baris.append(isi)
    try:
        pakai = shutil.disk_usage(BASE_DIR)
        baris.append("💾 Storage bebas %s dari %s"
                     % (_gb(pakai.free), _gb(pakai.total)))
    except OSError:
        pass
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            mem = fh.read()
        total = re.search(r"MemTotal:\s+([0-9]+)", mem)
        bebas = re.search(r"MemAvailable:\s+([0-9]+)", mem)
        if total and bebas:
            baris.append(
                "🧠 RAM bebas %s dari %s"
                % (_gb(int(bebas.group(1)) * 1024),
                   _gb(int(total.group(1)) * 1024)))
    except OSError:
        pass
    try:
        with open("/proc/uptime", encoding="utf-8") as fh:
            detik = float(fh.read().split()[0])
        baris.append("⏱️ HP nyala %d jam %d menit"
                     % (detik // 3600, (detik % 3600) // 60))
    except (OSError, ValueError, IndexError):
        pass
    baris.append("🤖 Bot versi %s, rangkaian: %s"
                 % (VERSI_BOT, ", ".join(daftar_rangkaian())))
    return "\n".join(baris)


def do_statushp(tg, chat_id):
    """/statushp: baterai, storage, RAM, uptime."""
    tg.send_message(chat_id, status_hp(),
                    reply_markup=main_menu_keyboard())


def layarmati_aktif(path=None):
    """Pilihan layar mati habis rangkaian. Default mati."""
    try:
        with open(path or LAYARMATI_PATH, encoding="utf-8") as fh:
            return bool(json.load(fh).get("aktif"))
    except (OSError, ValueError, AttributeError):
        return False


def set_layarmati(aktif, path=None):
    path = path or LAYARMATI_PATH
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump({"aktif": bool(aktif)}, fh)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    return bool(aktif)


def do_layarmati(tg, chat_id, arg):
    """/layarmati nyala|mati: layar mati sendiri habis kerja."""
    pilihan = str(arg or "").strip().lower()
    if pilihan in ("nyala", "on", "hidup"):
        set_layarmati(True)
        pesan = ("🌙 Layar mati sendiri NYALA bro. Habis "
                 "rangkaian selesai/berhenti/gagal dan "
                 "screenshot terkirim, layar dimatikan.")
    elif pilihan in ("mati", "off"):
        set_layarmati(False)
        pesan = "☀️ Layar mati sendiri MATI bro, layar dibiarkan nyala."
    else:
        pesan = ("Layar mati sendiri sekarang %s bro. "
                 "Ganti: /layarmati nyala atau /layarmati mati."
                 % ("NYALA" if layarmati_aktif() else "MATI"))
    tg.send_message(chat_id, pesan,
                    reply_markup=main_menu_keyboard())


def matikan_layar_nanti(jeda=3, tg=None, chat_id=None):
    """Matikan layar sesudah jeda, di thread terpisah."""
    def kerja():
        time.sleep(jeda)
        rc, _out, err = run_su("input keyevent 223")
        if rc != 0 and tg is not None and chat_id is not None:
            try:
                tg.send_message(
                    chat_id,
                    "🌙 Matikan layar gagal bro (rc=%d). %s"
                    % (rc, (err or "").strip()[:200]),
                    reply_markup=main_menu_keyboard())
            except Exception:
                pass
    threading.Thread(target=kerja, daemon=True).start()


def do_matilayar(tg, chat_id):
    """ /matilayar: matikan layar HP sekarang juga.

    Ditolak kalau rangkaian/aksi manual lagi jalan, biar
    tugas yang sedang pencet-pencet tidak rusak di tengah.
    """
    with rangkaian_state_lock:
        rangkaian_jalan = rangkaian_stop_event is not None
        nama_rangkaian = rangkaian_aktif_info.get("nama")
    with aksi_batal_lock:
        aksi_jalan = aksi_batal_event is not None
        nama_aksi = aksi_batal_info.get("nama")
    if rangkaian_jalan or aksi_jalan:
        tugas = ("rangkaian %s" % nama_rangkaian
                 if rangkaian_jalan else str(nama_aksi or "aksi"))
        tg.send_message(
            chat_id,
            "🌙 Belum bisa matikan layar bro, %s lagi jalan. "
            "Tunggu selesai atau kirim /stop dulu, baru "
            "/matilayar." % tugas,
            reply_markup=main_menu_keyboard())
        return False
    try:
        rc, out, _err = run_su("dumpsys power")
        if rc == 0 and screen_is_awake(out) is False:
            tg.send_message(chat_id, "🌙 Layar sudah mati bro.",
                            reply_markup=main_menu_keyboard())
            return True
    except Exception:
        pass
    tg.send_message(chat_id,
                    "🌙 Siap bro, layar dimatikan sekarang.",
                    reply_markup=main_menu_keyboard())
    matikan_layar_nanti(jeda=2, tg=tg, chat_id=chat_id)
    return True


def do_rollback(tg, chat_id, before_restart=None,
                bot_path=BOT_PATH, restart_func=None):
    """/rollback: balik ke bot.py.bak (versi sebelum update).

    File sekarang jadi bot.py.bak, jadi rollback lagi =
    balik ke versi ini. Owner-only dicek pemanggil.
    """
    bak = bot_path + ".bak"
    if not os.path.exists(bak):
        tg.send_message(chat_id, "Belum ada bot.py.bak bro, "
                                 "tidak ada versi lama buat "
                                 "balik.")
        return False
    with open(bak, "rb") as fh:
        data = fh.read()
    ok, reason = validate_update("bot.py", data)
    if not ok:
        tg.send_message(chat_id, "Rollback gagal: bot.py.bak "
                                 "tidak valid (%s). Tidak ada "
                                 "yang diganti." % reason)
        return False
    apply_update(data, bot_path=bot_path)
    tg.send_message(chat_id, "↩️ Rollback berhasil bro, bot "
                             "balik ke versi sebelumnya dan "
                             "restart sekarang. Kirim /versi "
                             "beberapa detik lagi.")
    if before_restart is not None:
        before_restart()
    sys.stdout.flush()
    if restart_func is not None:
        restart_func()
    else:
        os.execv(sys.executable, [sys.executable] + sys.argv)
    return True


def kembangkan_langkah(baris_list):
    """Variabel + ulang di file langkah jadi baris biasa.

    - set nama = nilai   -> simpan, baris berikutnya boleh
      pakai $nama (diganti nilainya).
    - ulang 3: <baris>   -> baris itu diulang 3 kali
      (maks 20, biar tidak muter selamanya).
    Baris lain lewat apa adanya sesudah ganti $nama.
    """
    variabel = {}
    hasil = []
    for baris in baris_list:
        teks = str(baris).strip()
        cocok = re.fullmatch(
            r"set\s+([A-Za-z][A-Za-z0-9_]*)\s*=\s*(.+)",
            teks, re.IGNORECASE)
        if cocok:
            variabel[cocok.group(1).lower()] = cocok.group(2).strip()
            continue
        for nama, nilai in variabel.items():
            teks = re.sub(r"\$" + nama + r"\b", nilai, teks,
                          flags=re.IGNORECASE)
        cocok = re.fullmatch(
            r"(?:ulang|ulangi)\s+([0-9]+)\s*:\s*(.+)",
            teks, re.IGNORECASE)
        if cocok:
            kali = max(1, min(int(cocok.group(1)), 20))
            hasil.extend([cocok.group(2).strip()] * kali)
        else:
            hasil.append(teks)
    return hasil


POPUP_KATA = ("ya", "tidak", "nanti", "ok", "oke", "izinkan",
              "tolak", "batal", "lanjut", "perangkat berbeda",
              "update", "perbarui", "tutup")


def deteksi_popup(elemen=None):
    """Tombol popup yang lagi tampil di layar. Daftar nama.

    Cuma deteksi buat laporan, bot tidak pencet apa-apa
    sendiri. Gagal baca struktur = daftar kosong.
    """
    if elemen is None:
        try:
            elemen = baca_struktur()
        except Exception:
            return []
    ketemu = []
    for kata in POPUP_KATA:
        for e in cari_elemen_struktur(elemen, kata):
            if e.get("bisa_dipencet") and \
                    _normal_tulisan(e.get("tulisan")) == kata:
                ketemu.append(e.get("tulisan"))
                break
    return ketemu


def do_ocrangka(tg, chat_id):
    """/ocrangka: baca angka di layar, catat ke log-angka.txt."""
    tg.send_message(chat_id, "Lagi baca angka di layar...")
    wake_screen()
    try:
        teks = baca_tulisan_layar()
    except OcrError as exc:
        tg.send_message(chat_id, "OCR gagal: %s" % exc,
                        reply_markup=main_menu_keyboard())
        return
    angka = re.findall(r"[0-9][0-9.,]*", teks or "")
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_ANGKA_PATH, "a", encoding="utf-8") as fh:
        fh.write("%s | %s\n" % (waktu, ", ".join(angka)))
    tg.send_message(
        chat_id,
        "🔢 Angka terbaca: %s\nSudah dicatat di log-angka.txt "
        "(%s). Lihat catatan: /logangka"
        % (", ".join(angka) if angka else "(tidak ada)", waktu),
        reply_markup=main_menu_keyboard())


def do_logangka(tg, chat_id):
    """/logangka: 10 catatan angka terakhir."""
    try:
        with open(LOG_ANGKA_PATH, encoding="utf-8",
                  errors="replace") as fh:
            baris = [b.rstrip() for b in fh if b.strip()]
    except OSError:
        baris = []
    tg.send_message(
        chat_id,
        "🔢 Catatan angka terakhir:\n" +
        ("\n".join(baris[-10:]) if baris
         else "(belum ada, pakai /ocrangka dulu)"),
        reply_markup=main_menu_keyboard())


def do_kalibrasi(tg, chat_id):
    """/kalibrasi: tabel titik persen -> pixel layar ini."""
    try:
        lebar, tinggi = screen_size()
    except Exception as exc:
        tg.send_message(chat_id, "Baca ukuran layar gagal: %s"
                                 % exc,
                        reply_markup=main_menu_keyboard())
        return
    baris = ["🎯 Kalibrasi layar %dx%d" % (lebar, tinggi),
             "tap% x y -> titik pixel:"]
    for persen in (10, 25, 50, 75, 90):
        baris.append("  %d%% -> x=%d, y=%d"
                     % (persen, lebar * persen // 100,
                        tinggi * persen // 100))
    baris.append("Contoh tengah layar: tap%% 50 50 = (%d, %d)"
                 % (lebar // 2, tinggi // 2))
    tg.send_message(chat_id, "\n".join(baris),
                    reply_markup=main_menu_keyboard())


def do_pasangboot(tg, chat_id):
    """/pasangboot: script Termux:Boot biar bot nyala sendiri."""
    folder = os.path.join(os.path.expanduser("~"),
                          ".termux", "boot")
    path = os.path.join(folder, "start-bot-rangkaian.sh")
    isi = ("#!/data/data/com.termux/files/usr/bin/sh\n"
           "# Bot rangkaian nyala sendiri habis HP restart.\n"
           "termux-wake-lock\n"
           "cd %s\n"
           "python bot.py >> bot-boot.log 2>&1 &\n" % BASE_DIR)
    try:
        os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(isi)
        os.chmod(path, 0o755)
    except OSError as exc:
        tg.send_message(chat_id, "Pasang script boot gagal: %s"
                                 % exc,
                        reply_markup=main_menu_keyboard())
        return
    tg.send_message(
        chat_id,
        "🚀 Script boot terpasang bro: %s\n"
        "Syaratnya aplikasi Termux:Boot dari F-Droid sudah "
        "terpasang dan dibuka sekali. Sesudah itu, HP restart "
        "= bot nyala sendiri. Tes: restart HP, tunggu "
        "se-2 menit, kirim /versi." % path,
        reply_markup=main_menu_keyboard())


def _notif_boleh(jenis, sekarang=None):
    """Anti-spam notif: satu jenis maks sekali per 6 jam."""
    sekarang = sekarang or time.time()
    try:
        with open(NOTIF_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        data = {}
    if sekarang - float(data.get(jenis) or 0) < 6 * 3600:
        return False
    data[jenis] = sekarang
    tmp = NOTIF_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    os.replace(tmp, NOTIF_PATH)
    return True


def cek_notif_sekali(tg, owner_id):
    """Notif baterai lemah / storage penuh. Daftar terkirim."""
    terkirim = []
    rc, out, _err = run_su("dumpsys battery")
    if rc == 0:
        level = re.search(r"level: ([0-9]+)", out)
        status = re.search(r"status: ([0-9]+)", out)
        if level and int(level.group(1)) <= 20 and \
                not (status and status.group(1) == "2") and \
                _notif_boleh("baterai"):
            tg.send_message(
                owner_id,
                "🔋 Baterai HP %s%% bro dan tidak lagi dicas. "
                "Cas dulu biar bot/jadwal tidak mati di tengah."
                % level.group(1))
            terkirim.append("baterai")
    try:
        bebas = shutil.disk_usage(BASE_DIR).free
    except OSError:
        bebas = None
    if bebas is not None and bebas < 1024 ** 3 and \
            _notif_boleh("storage"):
        tg.send_message(
            owner_id,
            "💾 Storage HP tinggal %s bro. Bersihkan sedikit "
            "biar bot tetap jalan." % _gb(bebas))
        terkirim.append("storage")
    return terkirim


def thread_notif(tg, owner_id):
    """Cek baterai/storage tiap 30 menit, notif kalau perlu."""
    while True:
        time.sleep(1800)
        try:
            cek_notif_sekali(tg, owner_id)
        except Exception as exc:
            print("Cek notif gagal: %s" % exc, flush=True)


def parse_langkah(baris):
    """Satu baris file langkah -> (jenis, nilai).

    - "tunggu 10" / "tunggu 10 detik" -> ("tunggu_detik", 10.0)
    - "tunggu teks Presence"          -> ("tunggu_teks", "Presence")
      ("tunggu text ..." juga boleh, sama persis)
    - "tunggu teks 540 1845 Presence" -> ("tunggu_teks_titik",
                                          (540, 1845, "Presence"))
      ("tunggu text 540 1845 ..." juga boleh)
    - "tap 540 1845"                  -> ("tap", (540, 1845))
    - "tap% 50 62"                    -> ("tap_persen", (50, 62))
    - "geser 540 1800 540 600 [ms]"   -> ("geser", (x1,y1,x2,y2,ms))
      ("swipe ..." juga boleh)
    - "geser% 50 80 50 30 [ms]"       -> ("geser_persen", (...))
    - "tahan 540 1200 [ms]"           -> ("tahan", (x, y, ms))
      ("longpress ..." juga boleh), "tahan% 50 62" -> persen
    - "doubletap 540 1200"            -> ("doubletap", (x, y))
      ("tap2" / "2tap" / "double tap" juga boleh),
      "doubletap% 50 62" -> persen
    - "back"/"kembali", "home"/"beranda", "recent"/"terbaru"
                                      -> ("keyevent", (kode, label))
    - "ketik Halo semua"              -> ("ketik", "Halo semua")
    - selain itu nama tombol         -> ("tombol", "Masuk")
    Format perintah dikenal tapi salah -> ("salah", baris),
    rangkaian berhenti jujur, tidak nebak.
    """
    teks = str(baris or "").strip()
    cocok = re.fullmatch(
        r"kalau\s+(tidak\s+)?(?:ada\s+)?te(?:ks|xt)\s+"
        r"(.+?)\s*:\s*(.+)", teks, re.IGNORECASE)
    if cocok:
        return ("kalau_teks",
                (bool(cocok.group(1)), cocok.group(2).strip(),
                 cocok.group(3).strip()))
    if re.match(r"kalau(\s|$)", teks, re.IGNORECASE):
        return "salah", teks
    cocok = re.fullmatch(
        r"tunggu\s+te(?:ks|xt)\s+([0-9]+)[ ,]+([0-9]+)\s+(.+)",
        teks, re.IGNORECASE)
    if cocok:
        return ("tunggu_teks_titik",
                (int(cocok.group(1)), int(cocok.group(2)),
                 cocok.group(3).strip()))
    cocok = re.fullmatch(
        r"tunggu\s+te(?:ks|xt)\s+(.+)", teks, re.IGNORECASE)
    if cocok:
        return "tunggu_teks", cocok.group(1).strip()
    cocok = re.fullmatch(
        r"tunggu\s+([0-9]+(?:[.,][0-9]+)?)(?:\s*detik)?",
        teks, re.IGNORECASE)
    if cocok:
        return "tunggu_detik", float(cocok.group(1).replace(",", "."))
    if re.match(r"tunggu(\s|$)", teks, re.IGNORECASE):
        return "salah", teks

    def angka_ok(*nilai):
        return all(0 <= v <= 10000 for v in nilai)

    def persen_ok(*nilai):
        return all(0 <= v <= 100 for v in nilai)

    # --- titik persen: tap% / geser% / tahan% / doubletap% ---
    cocok = re.fullmatch(
        r"(tap|geser|swipe|tahan|longpress|doubletap|tap2|2tap)%"
        r"\s+([0-9]+(?:\.[0-9]+)?)[ ,]+([0-9]+(?:\.[0-9]+)?)"
        r"(?:[ ,]+([0-9]+(?:\.[0-9]+)?)[ ,]+"
        r"([0-9]+(?:\.[0-9]+)?))?(?:\s+([0-9]+))?",
        teks, re.IGNORECASE)
    if cocok:
        perintah = cocok.group(1).lower()
        a, b = float(cocok.group(2)), float(cocok.group(3))
        c = float(cocok.group(4)) if cocok.group(4) else None
        d = float(cocok.group(5)) if cocok.group(5) else None
        durasi = int(cocok.group(6)) if cocok.group(6) else None
        if perintah == "tap":
            if c is not None or durasi is not None or \
                    not persen_ok(a, b):
                return "salah", teks
            return "tap_persen", (a, b)
        if perintah in ("geser", "swipe"):
            if c is None or not persen_ok(a, b, c, d):
                return "salah", teks
            durasi = 300 if durasi is None else durasi
            if not 50 <= durasi <= 10000:
                return "salah", teks
            return "geser_persen", (a, b, c, d, durasi)
        if perintah in ("tahan", "longpress"):
            # tahan% x y [ms]: angka ketiga dibaca durasi, bukan
            # titik kedua, jadi bentuk c/d tidak diterima di sini.
            if c is not None or not persen_ok(a, b):
                return "salah", teks
            durasi = 600 if durasi is None else durasi
            if not 100 <= durasi <= 10000:
                return "salah", teks
            return "tahan_persen", (a, b, durasi)
        # doubletap% / tap2% / 2tap%
        if c is not None or durasi is not None or \
                not persen_ok(a, b):
            return "salah", teks
        return "doubletap_persen", (a, b)
    if re.match(r"(tap|geser|swipe|tahan|longpress|doubletap|"
                r"tap2|2tap)%", teks, re.IGNORECASE):
        return "salah", teks

    # --- gerakan titik pixel ---
    cocok = re.fullmatch(
        r"(?:geser|swipe)\s+([0-9]+)[ ,]+([0-9]+)[ ,]+"
        r"([0-9]+)[ ,]+([0-9]+)(?:\s+([0-9]+))?",
        teks, re.IGNORECASE)
    if cocok:
        x1, y1, x2, y2 = (int(cocok.group(i)) for i in range(1, 5))
        durasi = int(cocok.group(5)) if cocok.group(5) else 300
        if not angka_ok(x1, y1, x2, y2) or \
                not 50 <= durasi <= 10000:
            return "salah", teks
        return "geser", (x1, y1, x2, y2, durasi)
    if re.match(r"(geser|swipe)(\s|$)", teks, re.IGNORECASE):
        return "salah", teks
    cocok = re.fullmatch(
        r"(?:tahan|longpress|tekan\s+lama)\s+([0-9]+)[ ,]+"
        r"([0-9]+)(?:\s+([0-9]+))?",
        teks, re.IGNORECASE)
    if cocok:
        x, y = int(cocok.group(1)), int(cocok.group(2))
        durasi = int(cocok.group(3)) if cocok.group(3) else 600
        if not angka_ok(x, y) or not 100 <= durasi <= 10000:
            return "salah", teks
        return "tahan", (x, y, durasi)
    if re.match(r"(tahan|longpress|tekan\s+lama)(\s|$)",
                teks, re.IGNORECASE):
        return "salah", teks
    cocok = re.fullmatch(
        r"(?:doubletap|double\s+tap|tap2|2tap)\s+([0-9]+)[ ,]+"
        r"([0-9]+)",
        teks, re.IGNORECASE)
    if cocok:
        x, y = int(cocok.group(1)), int(cocok.group(2))
        if not angka_ok(x, y):
            return "salah", teks
        return "doubletap", (x, y)
    if re.match(r"(doubletap|double\s+tap|tap2|2tap)(\s|$)",
                teks, re.IGNORECASE):
        return "salah", teks
    cocok = re.fullmatch(
        r"tap\s+([0-9]+)[ ,]+([0-9]+)", teks, re.IGNORECASE)
    if cocok:
        x, y = int(cocok.group(1)), int(cocok.group(2))
        if angka_ok(x, y):
            return "tap", (x, y)
        return "salah", teks
    if re.match(r"tap(\s|$)", teks, re.IGNORECASE):
        return "salah", teks

    # --- tombol sistem ---
    tombol_sistem = {
        "back": (4, "Back"), "kembali": (4, "Back"),
        "home": (3, "Home"), "beranda": (3, "Home"),
        "recent": (187, "Recent"), "recents": (187, "Recent"),
        "terbaru": (187, "Recent"),
    }
    if teks.lower() in tombol_sistem:
        return "keyevent", tombol_sistem[teks.lower()]
    if re.match(r"(back|kembali|home|beranda|recent|recents|"
                r"terbaru)\s+\S", teks, re.IGNORECASE):
        return "salah", teks

    cocok = re.fullmatch(r"ketik\s+(.+)", teks, re.IGNORECASE)
    if cocok:
        return "ketik", cocok.group(1).strip()
    if re.fullmatch(r"ketik", teks, re.IGNORECASE):
        return "salah", teks
    return "tombol", teks


def cari_kolom_teks(elemen):
    """Kolom teks yang siap diketik, atau None.

    Kolom = kelas EditText, enabled, ada titiknya. Yang lagi
    fokus (keyboard kebuka di situ) didahulukan. Tidak ada yang
    fokus dan kolomnya cuma satu = itu. Kolom banyak dan tidak
    ada yang fokus = None, bot tidak nebak kolom mana.
    """
    kolom = [e for e in (elemen or [])
             if e.get("kelas") == "EditText"
             and e.get("enabled") is not False
             and e.get("tengah")]
    if not kolom:
        return None
    fokus = [e for e in kolom if e.get("fokus")]
    if fokus:
        return fokus[0]
    if len(kolom) == 1:
        return kolom[0]
    return None


def ketik_teks(teks, elemen=None, tap=None, run=None, tidur=None):
    """Ketik teks di kolom teks layar. Kembalikan elemen kolomnya.

    Kolom dicari dari struktur, dipencet dulu, baru diketik kata
    per kata pakai input text (spasi = keyevent 62). Tiap kata
    di-shell_quote, jadi tanda baca/karakter khusus tidak jadi
    perintah shell. Kolom tidak ketemu/ambigu = lempar
    RuntimeError, tidak ketik apa-apa.
    """
    tap = tap or tap_screen
    run = run or run_su
    tidur = tidur or time.sleep
    if elemen is None:
        elemen = baca_struktur()
    kolom = cari_kolom_teks(elemen)
    if kolom is None:
        ada = [e for e in elemen if e.get("kelas") == "EditText"]
        if ada:
            raise RuntimeError(
                "kolom teksnya ada %d dan tidak ada yang lagi "
                "fokus, bot tidak nebak kolom mana. Pencet "
                "kolomnya dulu (langkah nama tombol/tap), baru "
                "baris ketik." % len(ada))
        raise RuntimeError(
            "kolom teks tidak ketemu di struktur layar, "
            "tidak ada yang diketik.")
    x, y = kolom["tengah"]
    tap(x, y)
    tidur(0.5)
    kata_list = str(teks).split(" ")
    for i, kata in enumerate(kata_list):
        if i:
            rc, _out, err = run("input keyevent 62")
            if rc != 0:
                raise RuntimeError(
                    "ketik spasi gagal (rc=%d) %s"
                    % (rc, err.strip()[:200]))
        if not kata:
            continue
        aman = kata.replace("%", "%%")
        rc, _out, err = run("input text " + shell_quote(aman))
        if rc != 0:
            raise RuntimeError(
                "ketik gagal (rc=%d) %s" % (rc, err.strip()[:200]))
    return kolom


def cek_batal():
    """Lempar AksiDibatalkan kalau user pencet Batalkan.

    Dipanggil di loop panjang (hapus kolom, ketik) supaya
    tombol Batalkan benar-benar menghentikan di tengah,
    bukan cuma pas bot kirim pesan berikutnya.
    """
    event = globals().get("aksi_batal_event")
    if event is not None and event.is_set():
        raise AksiDibatalkan()


def hapus_isi_kolom(elemen=None, tap=None, run=None, tidur=None,
                    baca=None):
    """Kosongkan kolom teks di layar. Kembalikan elemen kolomnya.

    Cara paling pasti di HP user: hapus dua arah dari
    posisi kursor. Klik 2x/3x dan tahan lama dari bot
    ditolak aplikasi (pakai tangan mau), Ctrl+A dan
    pindah ujung juga tidak diterima, jadi tidak dipakai.
    Bot pencet kolomnya, hapus ke kiri sebanyak huruf
    + cadangan, lalu hapus ke kanan sebanyak itu juga.
    Di mana pun kursornya, isi habis. Sesudahnya
    struktur dibaca ulang; masih sisa = ulangi maks
    3 putaran. Tombol Batalkan dicek terus di loop.
    """
    tap = tap or tap_screen
    run = run or run_su
    tidur = tidur or time.sleep
    baca = baca or baca_struktur
    if elemen is None:
        elemen = baca()
    kolom = cari_kolom_teks(elemen)
    if kolom is None:
        ada = [e for e in elemen if e.get("kelas") == "EditText"]
        if ada:
            raise RuntimeError(
                "kolom teksnya ada %d dan tidak ada yang lagi "
                "fokus, bot tidak nebak kolom mana. Pencet "
                "kolomnya dulu pakai /tandai atau /pencet, "
                "baru /hapuskolom." % len(ada))
        raise RuntimeError(
            "kolom teks tidak ketemu di struktur layar, "
            "tidak ada yang dihapus.")
    x, y = kolom["tengah"]
    tap(x, y)
    tidur(0.5)
    for _putaran in range(3):
        cek_batal()
        isi = str(kolom.get("tulisan") or "")
        if not isi:
            return kolom
        jumlah = len(isi) + 20
        # Satu perintah shell berisi semua Del: jauh lebih
        # cepat daripada su satu-satu per huruf.
        run("for i in $(seq 1 %d); do input keyevent 67; "
            "done" % jumlah)
        cek_batal()
        run("for i in $(seq 1 %d); do input keyevent 112; "
            "done" % jumlah)
        tidur(0.5)
        try:
            kolom_baru = cari_kolom_teks(baca())
        except Exception:
            return kolom
        if kolom_baru is None:
            return kolom
        kolom = kolom_baru
        x, y = kolom["tengah"]
    if str(kolom.get("tulisan") or ""):
        raise RuntimeError(
            "isi kolom masih sisa sesudah 3x hapus bro, "
            "coba /hapuskolom sekali lagi.")
    return kolom


def tunggu_teks_layar(kata, timeout=60, interval=3, baca=None,
                      baca_ocr=None, tidur=None, sekarang=None,
                      titik=None, baca_ocr_area=None,
                      stop_event=None):
    """Tunggu tulisan muncul di layar. True kalau muncul.

    Dicek dari struktur dulu (cepat + pasti), kalau belum ketemu
    dicek juga pakai OCR (tulisan yang tidak ada di struktur
    masih bisa kebaca dari gambar). Struktur gagal dibaca pas
    splash/loading atau OCR gagal = coba lagi, tidak langsung
    berhenti, sampai timeout habis.
    """
    baca = baca or baca_struktur
    baca_ocr = baca_ocr or baca_tulisan_layar
    baca_ocr_area = baca_ocr_area or baca_tulisan_area
    tidur = tidur or time.sleep
    sekarang = sekarang or time.monotonic
    batas = sekarang() + timeout
    while True:
        if stop_event is not None and stop_event.is_set():
            return False  # distop user, pemanggil membedakan
        try:
            elemen = baca()
            if titik:
                elemen = elemen_dekat_titik(
                    elemen, titik[0], titik[1])
            if cari_elemen_struktur(elemen, kata):
                return True
        except Exception:
            pass  # struktur belum kebaca, lanjut cek OCR / ulangi
        try:
            teks_ocr = (baca_ocr_area(titik[0], titik[1])
                        if titik else baca_ocr())
            if cari_baris_tulisan(teks_ocr, kata):
                return True
        except Exception:
            pass  # OCR gagal (mis. tesseract belum ada), ulangi saja
        sisa = batas - sekarang()
        if sisa <= 0:
            return False
        tidur(min(interval, sisa, 0.25)
              if stop_event is not None else min(interval, sisa))


def klasifikasi_warna(r, g, b):
    """Satu pixel -> "biru", "abu", atau None (warna lain).

    Biru = komponen biru jauh lebih tinggi dari merah/hijau,
    itu tombol aktifnya Worxspace. Abu = R, G, B hampir sama
    (tidak berwarna) dan terang-sedang, itu isian tombol
    disabled. Putih (latar/tulisan) dan hitam (tulisan) sengaja
    None, biar tombol biasa berlatar putih tidak ikut ditunggu.
    """
    if b >= 100 and b >= r + 40 and b >= g + 25:
        return "biru"
    if max(r, g, b) - min(r, g, b) <= 18 and 70 <= (r + g + b) / 3 <= 225:
        return "abu"
    return None


def warna_tombol_biru(x, y, bounds=None, data=None):
    """Tombol di titik itu sudah biru? True/False/None.

    Cadangan buat aplikasi Flutter yang enabled-nya selalu true
    walau tombolnya masih abu-abu: warna pixel di area tombol
    dicek dari screenshot sementara (file sementaranya dihapus
    screenshot_bytes sesudah dibaca, tidak disimpan). Beberapa
    titik di dalam kotak tombol disampling, bukan cuma tengahnya,
    biar tulisan putih di tengah tombol tidak menipu.
    True = sudah biru, boleh pencet. False = masih abu, tunggu.
    None = tidak bisa dipastikan (Pillow belum ada, screenshot
    blank, warna lain) = jangan halangi, enabled saja yang
    dipakai.
    """
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        if data is None:
            data = screenshot_bytes()
        gambar = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception:
        return None
    lebar, tinggi = gambar.size
    angka = re.findall(r"-?\d+", bounds or "")
    if len(angka) == 4:
        x1, y1, x2, y2 = (int(a) for a in angka)
    else:
        x1, y1, x2, y2 = x - 60, y - 30, x + 60, y + 30
    biru = abu = 0
    for fx in (0.2, 0.35, 0.5, 0.65, 0.8):
        for fy in (0.2, 0.35, 0.5, 0.65, 0.8):
            px = min(max(int(x1 + (x2 - x1) * fx), 0), lebar - 1)
            py = min(max(int(y1 + (y2 - y1) * fy), 0), tinggi - 1)
            hasil = klasifikasi_warna(*gambar.getpixel((px, py)))
            if hasil == "biru":
                biru += 1
            elif hasil == "abu":
                abu += 1
    if biru >= 2:
        return True
    if abu >= 8:
        return False
    return None


def tunggu_tombol_struktur(nama, timeout=60, interval=3, baca=None,
                           warna=None, tidur=None, sekarang=None,
                           stop_event=None):
    """Tunggu tombol bernama itu muncul DAN bisa dipencet.

    Elemennya atau None. Struktur dibaca ulang tiap interval
    detik sampai timeout. Worxspace yang masih splash/loading
    lama sering bikin baca struktur gagal (mis. null root node):
    itu BUKAN alasan berhenti, coba lagi terus sampai timeout
    habis. Baru kalau sampai timeout struktur tetap tidak pernah
    kebaca, lempar StrukturError terakhir biar laporannya jujur.

    Tombol ketemu tapi enabled=False (abu-abu/disabled) = belum
    dipencet, ditunggu sampai enabled. Enabled tapi warna
    pixelnya masih abu (Flutter kadang enabled selalu true
    walau abu) = ditunggu sampai biru. Warna tidak bisa
    dipastikan = tidak menghalangi. Yang dikembalikan elemen
    pertama yang cocok dan ada titiknya, sama urutan
    kecocokannya dengan /pencet.
    """
    baca = baca or baca_struktur
    warna = warna or warna_tombol_biru
    tidur = tidur or time.sleep
    sekarang = sekarang or time.monotonic
    batas = sekarang() + timeout
    error_terakhir = None
    pernah_kebaca = False
    while True:
        if stop_event is not None and stop_event.is_set():
            return None  # distop user, pemanggil membedakan
        try:
            elemen = baca()
        except StrukturError as exc:
            # Layar masih loading: sabar, coba lagi.
            error_terakhir = exc
            elemen = None
        if elemen is not None:
            pernah_kebaca = True
            for e in cari_elemen_struktur(elemen, nama):
                if not e.get("tengah"):
                    continue
                if e.get("enabled") is False:
                    break  # masih abu/disabled, tunggu putaran berikut
                x, y = e["tengah"]
                if warna(x, y, e.get("bounds")) is False:
                    break  # enabled tapi masih abu, tunggu biru
                return e
        sisa = batas - sekarang()
        if sisa <= 0:
            if not pernah_kebaca and error_terakhir is not None:
                raise error_terakhir
            return None
        tidur(min(interval, sisa, 0.25)
              if stop_event is not None else min(interval, sisa))


def _kirim_screenshot_rangkaian(tg, chat_id, caption):
    """Kirim screenshot, gagalnya dibalas teks saja."""
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)


# --- Stop rangkaian --------------------------------------------------
# Rangkaian manual jalan di thread pekerja, rangkaian jadwal di
# thread penjaga jam; dua-duanya mendaftarkan event stop di sini
# selagi jalan. Polling Telegram tetap bebas, jadi tombol Stop /
# perintah /stop bisa masuk dan menyalakan event itu. Mesin
# rangkaian mengecek event di antara langkah dan selama
# menunggu (tidur diiris pendek), jadi berhenti secepat mungkin
# tanpa memotong tap yang sedang dieksekusi.

def stop_rangkaian_keyboard():
    """Tombol Stop, cuma nempel di pesan mulai rangkaian.

    Bukan tombol menu utama: menu utama tetap 7 tombol.
    """
    return {"inline_keyboard": [[
        {"text": "⏹️ Batalkan",
         "callback_data": "aksi:stoprangkaian"}]]}


class _TgBatal:
    """Pembungkus Telegram: tombol Batalkan di tiap langkah.

    Pesan langkah rangkaian (diawali "Langkah") otomatis
    ditempeli tombol ⏹️ Batalkan, jadi user bisa
    membatalkan dari pesan langkah mana pun, tidak cuma
    pesan mulai. Pesan lain lewat apa adanya.
    """

    def __init__(self, tg):
        self._tg = tg

    def send_message(self, chat_id, text, reply_markup=None):
        if reply_markup is None and \
                str(text).startswith("Langkah "):
            reply_markup = stop_rangkaian_keyboard()
        return self._tg.send_message(
            chat_id, text, reply_markup=reply_markup)

    def __getattr__(self, nama):
        return getattr(self._tg, nama)


def _daftar_rangkaian_aktif(stop_event, nama, chat_id, sumber):
    global rangkaian_stop_event
    with rangkaian_state_lock:
        rangkaian_stop_event = stop_event
        rangkaian_aktif_info.clear()
        rangkaian_aktif_info.update(
            {"nama": nama, "chat_id": chat_id, "sumber": sumber})


def _hapus_rangkaian_aktif(stop_event):
    global rangkaian_stop_event
    with rangkaian_state_lock:
        if rangkaian_stop_event is stop_event:
            rangkaian_stop_event = None
            rangkaian_aktif_info.clear()


class AksiDibatalkan(Exception):
    """Aksi manual dibatalkan user lewat tombol Batalkan."""


aksi_batal_event = None
aksi_batal_info = {}
aksi_batal_lock = threading.Lock()


class _TgAksi:
    """Pembungkus Telegram buat aksi manual yang bisa dibatalkan.

    Pesan progres (diawali "Lagi") ditempeli tombol
    ⏹️ Batalkan. Kalau user membatalkan, kiriman berikutnya
    (pesan/foto hasil) dibatalkan dengan AksiDibatalkan,
    jadi aksi berhenti di titik aman berikutnya dan tidak
    lanjut pencet-pencet.
    """

    def __init__(self, tg, event):
        self._tg = tg
        self._event = event

    def _cek(self):
        if self._event.is_set():
            raise AksiDibatalkan()

    def send_message(self, chat_id, text, reply_markup=None):
        if reply_markup is None and \
                str(text).startswith("Lagi"):
            reply_markup = stop_rangkaian_keyboard()
        else:
            self._cek()
        return self._tg.send_message(
            chat_id, text, reply_markup=reply_markup)

    def send_photo(self, chat_id, photo_bytes, caption):
        self._cek()
        return self._tg.send_photo(chat_id, photo_bytes, caption)

    def __getattr__(self, nama):
        return getattr(self._tg, nama)


def jalankan_aksi_async(tg, chat_id, nama, func):
    """Jalanin aksi manual di thread, bisa dibatalkan.

    Polling Telegram tetap bebas, jadi tombol Batalkan /
    perintah /batal bisa masuk selagi aksi jalan (tandai,
    pencet, tap, ocr, struktur, screenshot, buka, dst).
    """
    global aksi_batal_event
    event = threading.Event()
    with aksi_batal_lock:
        aksi_batal_event = event
        aksi_batal_info.clear()
        aksi_batal_info.update({"nama": nama, "chat_id": chat_id})

    def pekerja():
        global aksi_batal_event
        try:
            func(_TgAksi(tg, event), chat_id)
        except AksiDibatalkan:
            try:
                tg.send_message(
                    chat_id,
                    "⏹️ Aksi %s dibatalkan bro, berhenti di "
                    "titik aman. Tidak lanjut pencet-pencet."
                    % nama,
                    reply_markup=main_menu_keyboard())
            except Exception:
                pass
        except Exception as exc:
            print("Aksi %s gagal: %s" % (nama, exc), flush=True)
            try:
                tg.send_message(chat_id, "Gagal: %s" % exc,
                                reply_markup=main_menu_keyboard())
            except Exception:
                pass
        finally:
            with aksi_batal_lock:
                if aksi_batal_event is event:
                    aksi_batal_event = None
                    aksi_batal_info.clear()

    threading.Thread(target=pekerja, daemon=True).start()
    return True


def minta_batalkan(tg, chat_id):
    """Tombol Batalkan / /batal: batalkan aksi + rangkaian."""
    global aksi_batal_event
    dibatalkan = []
    with aksi_batal_lock:
        event = aksi_batal_event
        nama = aksi_batal_info.get("nama")
    if event is not None:
        event.set()
        dibatalkan.append(nama or "aksi")
    if last_tandai.pop(chat_id, None):
        dibatalkan.append("pilihan tandai")
    with rangkaian_state_lock:
        rangkaian_event = rangkaian_stop_event
        rangkaian_nama = rangkaian_aktif_info.get("nama")
    if rangkaian_event is not None:
        rangkaian_event.set()
        dibatalkan.append("rangkaian " + str(rangkaian_nama or ""))
    if not dibatalkan:
        tg.send_message(
            chat_id,
            "Tidak ada aksi/rangkaian yang lagi jalan bro, "
            "jadi tidak ada yang dibatalkan.",
            reply_markup=main_menu_keyboard())
        return False
    tg.send_message(
        chat_id,
        "⏹️ Batalkan diminta bro: %s berhenti di titik aman "
        "berikutnya." % ", ".join(dibatalkan))
    return True


def minta_stop_rangkaian(tg, chat_id):
    """Tombol Stop / perintah /stop. True kalau ada yang distop."""
    with rangkaian_state_lock:
        event = rangkaian_stop_event
        info = dict(rangkaian_aktif_info)
    if event is None:
        tg.send_message(
            chat_id,
            "Tidak ada rangkaian yang lagi jalan bro, jadi "
            "tidak ada yang distop.")
        return False
    event.set()
    tg.send_message(
        chat_id,
        "⏹️ Stop diminta bro, rangkaian %s berhenti di titik "
        "aman berikutnya. Laporan akhirnya menyusul."
        % info.get("nama", "?"))
    return True


def _tidur_cek_stop(detik, stop_event=None):
    """Tidur, tapi bangun cepat kalau stop diminta.

    Kembalikan True kalau berhenti karena stop, False kalau
    tidurnya selesai normal.
    """
    if detik <= 0:
        return bool(stop_event is not None and stop_event.is_set())
    if stop_event is None:
        time.sleep(detik)
        return False
    # Event.wait bangun sendiri pas stop dinyalakan.
    return bool(stop_event.wait(detik))


def _do_rangkaian_isi(tg, chat_id, langkah=None,
                      nama_rangkaian=RANGKAIAN_DEFAULT,
                      stop_event=None, sumber="manual"):
    """Jalankan satu rangkaian berurutan, lapor tiap langkah.

    Langkah dibaca dari langkah-<nama>.txt di folder bot
    (masuk/gas/turu atau nama sendiri; bawaan belum ada = bot
    buatkan contohnya). Buka Worxspace dulu (izin otomatis
    lewat open_worxspace), lalu tiap baris dijalankan: nama
    tombol ditunggu muncul + bisa dipencet (enabled, tidak
    abu) maks 60 detik, "tunggu <detik>" diam menunggu,
    "tunggu teks <tulisan>" nunggu tulisan muncul di
    struktur/OCR maks 60 detik, "tap x y" / "tap% x y" klik
    titik, geser/tahan/doubletap/back/home/recent gerakan,
    "ketik <teks>" nulis di kolom teks.

    Stop (tombol Stop / /stop) dicek di antara langkah dan
    selama menunggu. Laporan akhir SELALU jelas: rangkaian
    apa, berapa langkah berhasil dari total, selesai /
    berhenti / gagal di langkah nomor berapa + isi barisnya,
    screenshot akhir, lalu menu utama lagi.
    Kembalikan dict hasil {"status", "berhasil", "total",
    "langkah", "baris"} buat pemanggil (jadwal/log/tes).
    """
    nama_rangkaian = (normalisasi_rangkaian(nama_rangkaian)
                      or RANGKAIAN_DEFAULT)
    if stop_event is not None:
        tg = _TgBatal(tg)
    nama_file = "langkah-%s.txt" % nama_rangkaian

    def laporan(status, berhasil, total, nomor=None, baris=None,
                alasan=""):
        if status == "selesai":
            kepala = "✅ Rangkaian %s SELESAI bro" % nama_rangkaian
        elif status == "berhenti":
            kepala = "⏹️ Rangkaian %s BERHENTI (distop) bro" \
                % nama_rangkaian
        else:
            kepala = "❌ Rangkaian %s GAGAL bro" % nama_rangkaian
        teks = "%s: %d dari %d langkah berhasil." \
            % (kepala, berhasil, total)
        if nomor is not None:
            teks += " Berhenti di langkah %d" % nomor
            if baris:
                teks += " \"%s\"" % baris
            teks += "."
        if alasan:
            teks += " " + alasan
        teks += " Ini screenshot akhirnya."
        _kirim_screenshot_rangkaian(tg, chat_id, teks)
        show_control_menu(tg, chat_id)
        if layarmati_aktif():
            matikan_layar_nanti()
        return {"status": status, "berhasil": berhasil,
                "total": total, "langkah": nomor, "baris": baris}

    if langkah is None:
        try:
            langkah = baca_langkah(nama_rangkaian)
        except (OSError, ValueError) as exc:
            return laporan(
                "gagal", 0, 0,
                alasan="Baca %s gagal: %s." % (nama_file, exc))
    langkah = [str(n).strip() for n in (langkah or [])
               if str(n).strip() and not str(n).strip().startswith("#")]
    langkah = kembangkan_langkah(langkah)
    total = len(langkah)
    if not langkah:
        return laporan(
            "gagal", 0, 0,
            alasan="%s masih kosong. Edit dari Telegram: "
                   "/editlangkah %s, atau /tambahlangkah %s Masuk."
                   % (nama_file, nama_rangkaian, nama_rangkaian))
    tg.send_message(
        chat_id,
        "▶️ Rangkaian %s mulai bro, %d langkah: %s\n"
        "Mau berhenti di tengah? Pencet tombol Stop ini "
        "atau kirim /stop."
        % (nama_rangkaian, total, " -> ".join(langkah)),
        reply_markup=stop_rangkaian_keyboard())
    if stop_event is not None and stop_event.is_set():
        return laporan("berhenti", 0, total, nomor=1,
                       baris=langkah[0],
                       alasan="Distop sebelum mulai.")
    wake_screen()
    try:
        open_worxspace()
    except Exception as exc:
        return laporan("gagal", 0, total, nomor=1,
                       baris=langkah[0],
                       alasan="Buka Worxspace gagal: %s." % exc)
    berhasil = 0
    for nomor, baris in enumerate(langkah, 1):
        if stop_event is not None and stop_event.is_set():
            return laporan("berhenti", berhasil, total,
                           nomor=nomor, baris=baris,
                           alasan="Distop sebelum langkah ini.")
        jenis, nilai = parse_langkah(baris)
        if jenis == "kalau_teks":
            negasi, kata, dalam = nilai
            ada = tunggu_teks_layar(
                kata, timeout=3, interval=1,
                stop_event=stop_event)
            if bool(ada) == negasi:
                berhasil += 1
                tg.send_message(
                    chat_id,
                    'Langkah %d/%d dilewati: tulisan "%s" %s, '
                    "syarat kalau tidak terpenuhi."
                    % (nomor, total, kata,
                       "ada" if ada else "tidak ada"))
                continue
            tg.send_message(
                chat_id,
                'Langkah %d/%d: syarat kalau terpenuhi '
                '("%s" %s), jalanin "%s"...'
                % (nomor, total, kata,
                   "ada" if ada else "tidak ada", dalam))
            baris = dalam
            jenis, nilai = parse_langkah(baris)

        def jeda_antar_langkah():
            """Jeda 2 detik antar langkah, bisa distop.

            Kembalikan laporan berhenti kalau stop diminta
            selama jeda, selain itu None (lanjut).
            """
            if nomor < total and _tidur_cek_stop(2, stop_event):
                return laporan(
                    "berhenti", berhasil, total, nomor=nomor + 1,
                    baris=langkah[nomor],
                    alasan="Distop sesudah langkah %d." % nomor)
            return None

        if jenis == "salah":
            return laporan(
                "gagal", berhasil, total, nomor=nomor, baris=baris,
                alasan="Format barisnya salah. Contoh benar: %s."
                       % CONTOH_BARIS_BENAR)
        if jenis == "tunggu_detik":
            tg.send_message(
                chat_id,
                "Langkah %d/%d: tunggu %g detik..."
                % (nomor, total, nilai))
            if _tidur_cek_stop(nilai, stop_event):
                return laporan(
                    "berhenti", berhasil, total, nomor=nomor,
                    baris=baris,
                    alasan="Distop selagi menunggu.")
            berhasil += 1
            tg.send_message(
                chat_id,
                "Langkah %d/%d beres: tunggu %g detik selesai."
                % (nomor, total, nilai))
            continue
        if jenis in ("tap", "tap_persen", "geser", "geser_persen",
                     "tahan", "tahan_persen", "doubletap",
                     "doubletap_persen", "keyevent"):
            # Gerakan langsung: titik pixel, titik persen,
            # geser/tahan/doubletap, tombol sistem.
            try:
                if jenis == "tap":
                    x, y = nilai
                    label = "klik titik (%d, %d)" % (x, y)
                    tg.send_message(
                        chat_id, "Langkah %d/%d: %s..."
                        % (nomor, total, label))
                    tap_screen(x, y)
                elif jenis == "tap_persen":
                    x, y = titik_persen(nilai[0], nilai[1])
                    label = ("klik tap%% %g %g di titik (%d, %d)"
                             % (nilai[0], nilai[1], x, y))
                    tg.send_message(
                        chat_id, "Langkah %d/%d: %s..."
                        % (nomor, total, label))
                    tap_screen(x, y)
                elif jenis in ("geser", "geser_persen"):
                    if jenis == "geser_persen":
                        x1, y1 = titik_persen(nilai[0], nilai[1])
                        x2, y2 = titik_persen(nilai[2], nilai[3])
                        label = ("geser%% %g %g ke %g %g "
                                 "((%d, %d) ke (%d, %d))"
                                 % (nilai[0], nilai[1], nilai[2],
                                    nilai[3], x1, y1, x2, y2))
                    else:
                        x1, y1, x2, y2 = nilai[:4]
                        label = ("geser (%d, %d) ke (%d, %d)"
                                 % (x1, y1, x2, y2))
                    tg.send_message(
                        chat_id, "Langkah %d/%d: %s..."
                        % (nomor, total, label))
                    swipe_screen(x1, y1, x2, y2, nilai[4])
                elif jenis in ("tahan", "tahan_persen"):
                    if jenis == "tahan_persen":
                        x, y = titik_persen(nilai[0], nilai[1])
                        label = ("tahan%% %g %g di titik (%d, %d) "
                                 "%d ms" % (nilai[0], nilai[1],
                                            x, y, nilai[2]))
                    else:
                        x, y = nilai[0], nilai[1]
                        label = ("tahan titik (%d, %d) %d ms"
                                 % (x, y, nilai[2]))
                    tg.send_message(
                        chat_id, "Langkah %d/%d: %s..."
                        % (nomor, total, label))
                    longpress_screen(x, y, nilai[2])
                elif jenis in ("doubletap", "doubletap_persen"):
                    if jenis == "doubletap_persen":
                        x, y = titik_persen(nilai[0], nilai[1])
                        label = ("doubletap%% %g %g di titik "
                                 "(%d, %d)"
                                 % (nilai[0], nilai[1], x, y))
                    else:
                        x, y = nilai
                        label = "doubletap titik (%d, %d)" % (x, y)
                    tg.send_message(
                        chat_id, "Langkah %d/%d: %s..."
                        % (nomor, total, label))
                    doubletap_screen(x, y)
                else:  # keyevent back/home/recent
                    label = "tombol %s" % nilai[1]
                    tg.send_message(
                        chat_id, "Langkah %d/%d: pencet %s..."
                        % (nomor, total, label))
                    press_keyevent(nilai[0])
            except Exception as exc:
                return laporan(
                    "gagal", berhasil, total, nomor=nomor,
                    baris=baris,
                    alasan="Gerakan \"%s\" gagal: %s." % (baris, exc))
            berhasil += 1
            tg.send_message(
                chat_id,
                "Langkah %d/%d beres: %s." % (nomor, total, label))
            berhenti = jeda_antar_langkah()
            if berhenti is not None:
                return berhenti
            continue
        if jenis == "ketik":
            tg.send_message(
                chat_id,
                'Langkah %d/%d: nulis "%s" di kolom teks...'
                % (nomor, total, nilai))
            try:
                kolom = ketik_teks(nilai)
            except Exception as exc:
                return laporan(
                    "gagal", berhasil, total, nomor=nomor,
                    baris=baris,
                    alasan="Ketik gagal: %s" % exc)
            x, y = kolom["tengah"]
            berhasil += 1
            tg.send_message(
                chat_id,
                'Langkah %d/%d beres: "%s" diketik di kolom '
                "(%d, %d)." % (nomor, total, nilai, x, y))
            berhenti = jeda_antar_langkah()
            if berhenti is not None:
                return berhenti
            continue
        if jenis in ("tunggu_teks", "tunggu_teks_titik"):
            if jenis == "tunggu_teks_titik":
                x, y, kata = nilai
                titik = (x, y)
                where = " di sekitar titik (%d, %d)" % (x, y)
            else:
                kata = nilai
                titik = None
                where = ""
            tg.send_message(
                chat_id,
                'Langkah %d/%d: nunggu tulisan "%s"%s muncul '
                "(maks 60 detik)..." % (nomor, total, kata, where))
            ketemu = tunggu_teks_layar(
                kata, timeout=60, interval=3, titik=titik,
                stop_event=stop_event)
            if stop_event is not None and stop_event.is_set():
                return laporan(
                    "berhenti", berhasil, total, nomor=nomor,
                    baris=baris,
                    alasan="Distop selagi nunggu tulisan.")
            if not ketemu:
                return laporan(
                    "gagal", berhasil, total, nomor=nomor,
                    baris=baris,
                    alasan='Tulisan "%s"%s TIDAK muncul-muncul '
                           "dalam 60 detik. Cek tulisannya di %s, "
                           "samakan dengan yang di layar."
                           % (kata, where, nama_file))
            berhasil += 1
            tg.send_message(
                chat_id,
                'Langkah %d/%d beres: tulisan "%s" sudah muncul%s.'
                % (nomor, total, kata, where))
            continue
        # Sisanya: nama tombol dari struktur.
        nama = nilai
        tg.send_message(
            chat_id,
            'Langkah %d/%d: nunggu tombol "%s" muncul dan bisa '
            "dipencet (maks 60 detik, Worxspace loading lama / "
            "tombol masih abu ditunggu)..."
            % (nomor, total, nama))
        try:
            ketemu = tunggu_tombol_struktur(
                nama, timeout=60, interval=3,
                stop_event=stop_event)
        except StrukturError as exc:
            if stop_event is not None and stop_event.is_set():
                return laporan(
                    "berhenti", berhasil, total, nomor=nomor,
                    baris=baris,
                    alasan="Distop selagi nunggu tombol.")
            return laporan(
                "gagal", berhasil, total, nomor=nomor, baris=baris,
                alasan="Baca struktur tetap gagal sesudah "
                       "dicoba berulang 60 detik (%s)." % exc)
        if stop_event is not None and stop_event.is_set():
            return laporan(
                "berhenti", berhasil, total, nomor=nomor,
                baris=baris,
                alasan="Distop selagi nunggu tombol.")
        if ketemu is None:
            return laporan(
                "gagal", berhasil, total, nomor=nomor, baris=baris,
                alasan='Tombol "%s" TIDAK muncul / belum bisa '
                       "dipencet (masih abu) dalam 60 detik, "
                       "tidak ada yang dipencet di langkah ini. "
                       "Cek nama tombolnya pakai /struktur, "
                       "samakan dengan %s.%s"
                       % (nama, nama_file,
                          (" Popup terdeteksi di layar: "
                           + ", ".join(deteksi_popup())
                           + ". Mungkin popup itu yang "
                           "menghalangi.")
                          if deteksi_popup() else ""))
        x, y = ketemu["tengah"]
        try:
            tap_screen(x, y)
        except Exception as exc:
            return laporan(
                "gagal", berhasil, total, nomor=nomor, baris=baris,
                alasan='Tombol "%s" ketemu di (%d, %d) tapi tap '
                       "gagal: %s." % (nama, x, y, exc))
        berhasil += 1
        tg.send_message(
            chat_id,
            'Langkah %d/%d beres: "%s" dipencet di (%d, %d).'
            % (nomor, total, ketemu["tulisan"], x, y))
        berhenti = jeda_antar_langkah()
        if berhenti is not None:
            return berhenti
    # Semua langkah beres: jeda screenshot seperti biasa.
    # Stop di titik ini tidak mengubah hasil, memang sudah selesai.
    time.sleep(get_screenshot_delay())
    return laporan("selesai", berhasil, total)


def do_rangkaian(tg, chat_id, langkah=None, nama_rangkaian=None):
    """Rangkaian manual: tanya rangkaian dulu, atau langsung jalan.

    nama_rangkaian terisi = langsung jalan rangkaian itu
    (harus ada: bawaan atau file langkah-<nama>.txt).
    langkah terisi (tes/pemakaian lama) = langsung jalan
    langkah itu. Dua-duanya kosong = tampilkan pilihan
    rangkaian, belum ada yang dijalankan.

    Jalan di THREAD PEKERJA sambil pegang aksi_lock, biar
    polling Telegram tetap bebas menerima /stop dan jadwal
    tidak tabrakan. Kembalikan True kalau rangkaian dimulai.
    """
    global rangkaian_thread
    if langkah is None and nama_rangkaian is None:
        tampilkan_pilihan_rangkaian(tg, chat_id)
        return False
    nama = normalisasi_rangkaian(nama_rangkaian)
    if nama is None or not rangkaian_ada(nama):
        tg.send_message(
            chat_id,
            "Rangkaian %s tidak ada bro. Yang ada: %s. Bikin "
            "baru: /buatrangkaian <nama>."
            % (nama_rangkaian, ", ".join(daftar_rangkaian())),
            reply_markup=pilihan_rangkaian_keyboard("rangkaian"))
        return False
    if not aksi_lock.acquire(blocking=False):
        tg.send_message(chat_id, "Sabar bro, rangkaian/jadwal "
                                 "sebelumnya masih jalan. "
                                 "Stop: /stop")
        return False
    stop_event = threading.Event()
    _daftar_rangkaian_aktif(stop_event, nama, chat_id, "manual")

    def pekerja():
        try:
            _do_rangkaian_isi(tg, chat_id, langkah,
                              nama_rangkaian=nama,
                              stop_event=stop_event,
                              sumber="manual")
        except Exception as exc:
            print("Rangkaian manual gagal: %s" % exc, flush=True)
            try:
                tg.send_message(
                    chat_id,
                    "❌ Rangkaian %s gagal di tengah bro: %s"
                    % (nama, exc),
                    reply_markup=main_menu_keyboard())
            except Exception:
                pass
        finally:
            _hapus_rangkaian_aktif(stop_event)
            aksi_lock.release()

    rangkaian_thread = threading.Thread(target=pekerja,
                                        daemon=True)
    rangkaian_thread.start()
    return True


# --- Jadwal otomatis -------------------------------------------------
# Thread penjaga jam bangun tiap 20 detik, bandingkan jam HP
# sekarang dengan daftar JADWAL. Cocok + jadwal nyala + belum
# pernah jalan di menit itu = ganti profil, cek aktif, rangkaian.
# Catatan terakhir jalan disimpan di jadwal.json SEBELUM jalan,
# jadi restart di menit yang sama tidak bikin jalan dobel.

def load_jadwal_state(path=None):
    path = path or JADWAL_PATH
    """Baca jadwal.json. Rusak/belum ada = nyala, belum ada riwayat."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        terakhir = data.get("terakhir") or []
        return {"aktif": bool(data.get("aktif", True)),
                "terakhir": [str(x) for x in terakhir][-200:]}
    except (OSError, ValueError, TypeError, AttributeError):
        return {"aktif": True, "terakhir": []}


def save_jadwal_state(state, path=None):
    path = path or JADWAL_PATH
    """Simpan jadwal.json atomik (tmp + fsync + replace)."""
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump({"aktif": bool(state.get("aktif", True)),
                   "terakhir": list(state.get("terakhir") or [])[-200:]},
                  fh)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, path)


def jadwal_aktif(path=None):
    return load_jadwal_state(path)["aktif"]


def set_jadwal_aktif(aktif, path=None):
    state = load_jadwal_state(path)
    state["aktif"] = bool(aktif)
    save_jadwal_state(state, path)
    return state["aktif"]


def validasi_jam(teks):
    """Jam 'JJ:MM' valid -> 'JJ:MM' rapi, selain itu None.

    Jam 00-23, menit 00-59. '4:16' diterima, dirapikan '04:16'.
    """
    cocok = re.fullmatch(r"([0-9]{1,2}):([0-9]{2})",
                         str(teks or "").strip())
    if not cocok:
        return None
    jam, menit = int(cocok.group(1)), int(cocok.group(2))
    if jam > 23 or menit > 59:
        return None
    return "%02d:%02d" % (jam, menit)


def validasi_tanggal(teks):
    """Tanggal 'YYYY-MM-DD' valid -> teks rapi, selain itu None.

    Harus tanggal beneran di kalender (2026-02-30 ditolak).
    """
    teks = str(teks or "").strip()
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", teks):
        return None
    try:
        tanggal = datetime.datetime.strptime(teks, "%Y-%m-%d").date()
    except ValueError:
        return None
    return tanggal.isoformat()


def _baris_jadwal_valid(baris):
    """Satu baris jadwal -> (tanggal, jam, nama, rangkaian).

    tanggal None = jalan tiap hari (format lama). rangkaian
    salah satu masuk/gas/turu; tidak ada/kosong = masuk
    (jadwal lama sebelum ada 3 rangkaian). Format yang
    diterima, biar jadwal-user.json lama tetap kebaca:
      {"jam": "04:16", "nama": "Moto g45"}            tiap hari
      {"tanggal": "2026-12-15", "jam": ..., "nama": ...,
       "rangkaian": "gas"}                            sekali
      ["04:16", "Moto g45"]                           tiap hari
      ["2026-12-15", "04:16", "Moto g45"]             sekali
      ["2026-12-15", "04:16", "Moto g45", "turu"]     sekali
    Rangkaian tidak dikenal = baris tidak valid.
    """
    tanggal = None
    rangkaian = None
    if isinstance(baris, dict):
        tanggal = baris.get("tanggal", baris.get("date"))
        jam = baris.get("jam")
        nama = baris.get("nama", baris.get("name"))
        rangkaian = baris.get("rangkaian", baris.get("langkah"))
    else:
        try:
            isi = list(baris)
        except TypeError:
            return None
        if len(isi) == 2:
            jam, nama = isi
        elif len(isi) == 3:
            tanggal, jam, nama = isi
        elif len(isi) == 4:
            tanggal, jam, nama, rangkaian = isi
        else:
            return None
    if tanggal is not None:
        tanggal = validasi_tanggal(tanggal)
        if tanggal is None:
            return None
    rangkaian = normalisasi_rangkaian(rangkaian)
    if rangkaian is None:
        return None
    jam = validasi_jam(jam)
    nama = str(nama or "").strip()
    return (tanggal, jam, nama, rangkaian) if jam and nama else None


def load_jadwal_user(path=None):
    """Baca jadwal-user.json: jadwal tambahan + bawaan disembunyikan.

    Format file: {"jadwal": [{"jam": "04:16", "nama": "Moto g45"},
    {"tanggal": "2026-12-15", "jam": "04:16", "nama": "Moto g45",
    "rangkaian": "gas"}], "sembunyi_bawaan": [["05:30",
    "Moto g45"]]}. Tanpa "tanggal" = tiap hari (format lama),
    pakai "tanggal" = jalan sekali di tanggal itu saja. Tanpa
    "rangkaian" = rangkaian masuk (jadwal lama). File
    rusak/belum ada = kosong, jadwal bawaan tetap jalan.
    """
    path = path or JADWAL_USER_PATH
    hasil = {"jadwal": [], "sembunyi_bawaan": []}
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError, TypeError):
        return hasil
    if isinstance(data, list):  # format lama: daftar baris saja
        data = {"jadwal": data}
    if not isinstance(data, dict):
        return hasil
    for kunci in hasil:
        for baris in data.get(kunci) or []:
            valid = _baris_jadwal_valid(baris)
            if valid:
                hasil[kunci].append(valid)
    return hasil


def save_jadwal_user(data, path=None):
    """Simpan jadwal-user.json atomik (tmp + fsync + replace)."""
    path = path or JADWAL_USER_PATH
    def bentuk(baris):
        # Tiap hari + rangkaian masuk ditulis TANPA tanggal dan
        # TANPA rangkaian, persis format lama, jadi file tetap
        # kebaca versi bot sebelumnya juga. Rangkaian gas/turu
        # ditulis sebagai "rangkaian": "gas"/"turu".
        tanggal, jam, nama, rangkaian = baris
        hasil = {}
        if tanggal:
            hasil["tanggal"] = tanggal
        hasil["jam"] = jam
        hasil["nama"] = nama
        if rangkaian != RANGKAIAN_DEFAULT:
            hasil["rangkaian"] = rangkaian
        return hasil

    isi = {
        "jadwal": [bentuk(baris)
                   for baris in data.get("jadwal") or []],
        "sembunyi_bawaan": [
            [baris[1], baris[2]]
            if baris[0] is None
            and baris[3] == RANGKAIAN_DEFAULT
            else bentuk(baris)
            for baris in data.get("sembunyi_bawaan") or []],
    }
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(isi, fh, ensure_ascii=False, indent=2)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, path)


def semua_jadwal(path=None):
    """Daftar gabungan bawaan + tambahan user, urut tampil /jadwal.

    Tiap entri: {"tanggal" (None = tiap hari), "jam", "nama",
    "rangkaian": "masuk"/"gas"/"turu" (lama = masuk),
    "sumber": "bawaan"/"tambahan",
    "indeks_user": posisi di jadwal-user.json atau None}.
    Jadwal bawaan yang sudah dihapus lewat /hapusjadwal
    disembunyikan (dicatat di jadwal-user.json), jadi nomor di
    /jadwal selalu cocok dengan yang benar-benar jalan.
    """
    data = load_jadwal_user(path)
    sembunyi = {}
    for baris in data["sembunyi_bawaan"]:
        sembunyi[baris] = sembunyi.get(baris, 0) + 1
    hasil = []
    for baris in JADWAL:
        valid = _baris_jadwal_valid(baris)
        if not valid:
            continue
        if sembunyi.get(valid, 0) > 0:
            sembunyi[valid] -= 1
            continue
        hasil.append({"tanggal": valid[0], "jam": valid[1],
                      "nama": valid[2], "rangkaian": valid[3],
                      "sumber": "bawaan", "indeks_user": None})
    for i, (tanggal, jam, nama, rangkaian) in \
            enumerate(data["jadwal"]):
        hasil.append({"tanggal": tanggal, "jam": jam, "nama": nama,
                      "rangkaian": rangkaian,
                      "sumber": "tambahan", "indeks_user": i})
    return hasil


def jadwal_valid(jadwal=None, path=None):
    """Daftar (tanggal, jam, nama, rangkaian) yang jalan.

    tanggal None = tiap hari, tanggal terisi = sekali di
    tanggal itu saja. rangkaian masuk/gas/turu, jadwal lama
    tanpa rangkaian = masuk.

    Kalau jadwal diberikan eksplisit, cuma daftar itu yang
    disaring (buat tes / pemakaian lama).
    """
    if jadwal is not None:
        hasil = []
        for baris in jadwal:
            valid = _baris_jadwal_valid(baris)
            if valid:
                hasil.append(valid)
        return hasil
    return [(e["tanggal"], e["jam"], e["nama"], e["rangkaian"])
            for e in semua_jadwal(path)]


def _tulis_log_jadwal(tanggal, jam, nama, hasil, log_path=None,
                      rangkaian=RANGKAIAN_DEFAULT):
    """Tambah baris ke log-jadwal.txt: tanggal jam profil rangkaian hasil."""
    path = log_path or LOG_JADWAL_PATH
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("%s %s -> %s [rangkaian %s] : %s\n"
                 % (tanggal, jam, nama,
                    normalisasi_rangkaian(rangkaian)
                    or RANGKAIAN_DEFAULT, hasil))
        fh.flush()
        os.fsync(fh.fileno())


def _hapus_entri_jadwal(tanggal, jam, nama, path=None,
                        rangkaian=RANGKAIAN_DEFAULT):
    """Hapus entri persis (tanggal, jam, nama, rangkaian).

    Jadwal tambahan dihapus dari jadwal-user.json, jadwal
    bawaan disembunyikan persisten di file yang sama. Jadwal
    harian (tanggal None) tidak pernah dihapus di sini.
    Kembalikan jumlah entri yang dihapus.
    """
    if tanggal is None:
        return 0
    kunci = (tanggal, jam, nama,
             normalisasi_rangkaian(rangkaian)
             or RANGKAIAN_DEFAULT)
    data = load_jadwal_user(path)
    sebelum = len(data["jadwal"])
    data["jadwal"] = [b for b in data["jadwal"] if b != kunci]
    dihapus = sebelum - len(data["jadwal"])
    bawaan = sum(1 for baris in JADWAL
                 if _baris_jadwal_valid(baris) == kunci)
    sudah_sembunyi = sum(1 for b in data["sembunyi_bawaan"]
                         if b == kunci)
    bawaan_aktif = max(0, bawaan - sudah_sembunyi)
    for _ in range(bawaan_aktif):
        data["sembunyi_bawaan"].append(kunci)
    dihapus += bawaan_aktif
    if dihapus:
        save_jadwal_user(data, path)
    return dihapus


def pindah_jadwal_ke_log(tanggal, jam, nama, hasil, path=None,
                         log_path=None,
                         rangkaian=RANGKAIAN_DEFAULT):
    """Pindah satu jadwal bertanggal ke log-jadwal.txt.

    Tulis log dulu, baru hapus dari daftar aktif. Jadwalnya
    sudah tidak ada di daftar aktif = tidak ditulis lagi,
    biar log tidak dobel. Gagal tulis log = jadwal tetap di
    daftar aktif, tidak hilang diam-diam. True kalau pindah.
    """
    if tanggal is None:
        return False
    with jadwal_log_lock:
        rangkaian = (normalisasi_rangkaian(rangkaian)
                     or RANGKAIAN_DEFAULT)
        ada = any((e["tanggal"], e["jam"], e["nama"],
                   e["rangkaian"])
                  == (tanggal, jam, nama, rangkaian)
                  for e in semua_jadwal(path))
        if not ada:
            return False
        try:
            _tulis_log_jadwal(tanggal, jam, nama, hasil, log_path,
                              rangkaian=rangkaian)
        except OSError as exc:
            print("Tulis log-jadwal.txt gagal: %s" % exc,
                  flush=True)
            return False
        _hapus_entri_jadwal(tanggal, jam, nama, path,
                            rangkaian=rangkaian)
        return True


def bersihkan_jadwal_lewat(sekarang=None, path=None, log_path=None,
                           state_path=None):
    """Pindah jadwal bertanggal yang sudah lewat ke log.

    Lewat = tanggalnya sebelum hari ini, atau hari ini tapi
    jamnya sudah lewat menit ini. Hasilnya di log: "sudah
    jalan" kalau kunci anti dobelnya tercatat di jadwal.json,
    selain itu "lewat, tidak jalan" (ditambah catatan jadwal
    mati kalau memang lagi mati). Jadwal harian dan jadwal
    bertanggal yang belum lewat tidak disentuh.
    Kembalikan daftar (tanggal, jam, nama, rangkaian, hasil).
    """
    sekarang = sekarang or datetime.datetime.now()
    hari_ini = sekarang.strftime("%Y-%m-%d")
    jam_ini = sekarang.strftime("%H:%M")
    state = load_jadwal_state(state_path)
    pindah = []
    with jadwal_log_lock:
        sudah = set()
        for entri in semua_jadwal(path):
            tanggal, jam, nama, rangkaian = (
                entri["tanggal"], entri["jam"], entri["nama"],
                entri["rangkaian"])
            if tanggal is None:
                continue  # harian: tetap ada
            if tanggal > hari_ini:
                continue
            if tanggal == hari_ini and jam >= jam_ini:
                continue  # belum lewat / lagi jamnya
            if (tanggal, jam, nama, rangkaian) in sudah:
                continue  # dobel bawaan+tambahan: satu log saja
            sudah.add((tanggal, jam, nama, rangkaian))
            kunci = "%s %s|%s|sekali" % (tanggal, jam, nama)
            if rangkaian != RANGKAIAN_DEFAULT:
                kunci += "|" + rangkaian
            if kunci in state["terakhir"]:
                hasil = "sudah jalan"
            elif not state["aktif"]:
                hasil = "lewat, tidak jalan (jadwal mati)"
            else:
                hasil = "lewat, tidak jalan"
            if pindah_jadwal_ke_log(tanggal, jam, nama, hasil,
                                    path=path, log_path=log_path,
                                    rangkaian=rangkaian):
                pindah.append((tanggal, jam, nama, rangkaian,
                               hasil))
    return pindah


def format_jadwal(path=None, sekarang=None, log_path=None,
                  state_path=None):
    # Jadwal sekali yang sudah lewat dipindah ke log-jadwal.txt
    # dulu, biar daftar ini isinya cuma yang belum lewat.
    bersihkan_jadwal_lewat(sekarang=sekarang, path=path,
                           log_path=log_path, state_path=state_path)
    baris = ["🕐 Jadwal rangkaian: %s"
             % ("NYALA" if jadwal_aktif(state_path) else "MATI")]
    daftar = semua_jadwal(path)
    if not daftar:
        baris.append("Belum ada jadwal. Tambah lewat Telegram: "
                     "/tambahjadwal 04:16 Moto g45 atau tombol "
                     "➕ Tambah Jadwal.")
    for i, entri in enumerate(daftar, 1):
        kapan = ("%s %s, sekali" % (entri["tanggal"], entri["jam"])
                 if entri["tanggal"]
                 else "%s, tiap hari" % entri["jam"])
        baris.append("%d. %s -> %s [rangkaian %s] (%s)"
                     % (i, kapan, entri["nama"],
                        entri["rangkaian"], entri["sumber"]))
    for nama_rangkaian in daftar_rangkaian():
        try:
            langkah = baca_langkah(nama_rangkaian)
        except (OSError, ValueError):
            langkah = LANGKAH_RANGKAIAN
        baris.append("\nLangkah %s (langkah-%s.txt): %s"
                     % (nama_rangkaian, nama_rangkaian,
                        " -> ".join(langkah)
                        if langkah else "(kosong)"))
    baris.append("Tambah tiap hari: /tambahjadwal JJ:MM Nama Profil")
    baris.append("Tambah sekali: /tambahjadwal YYYY-MM-DD "
                 "JJ:MM Nama Profil")
    baris.append("Pilih rangkaian: /tambahjadwal gas JJ:MM "
                 "Nama Profil (rangkaian yang ada: %s; tanpa "
                 "itu = masuk)" % ", ".join(daftar_rangkaian()))
    baris.append("Hapus: /hapusjadwal <nomor di daftar ini>")
    baris.append("Jadwal sekali yang sudah lewat/sudah jalan "
                 "pindah ke log-jadwal.txt di folder bot.")
    baris.append("Matikan: /jadwalmati  Nyalakan: /jadwalnyala")
    return "\n".join(baris)


def do_jadwal(tg, chat_id):
    tg.send_message(chat_id, format_jadwal(),
                    reply_markup=main_menu_keyboard())


def simpan_jadwal_baru(jam_teks, nama_profil, tanggal_teks=None,
                       path=None, sekarang=None,
                       rangkaian=RANGKAIAN_DEFAULT):
    """Validasi + simpan satu jadwal tambahan. (ok, pesan).

    tanggal_teks None = tiap hari. Terisi = jalan sekali di
    tanggal itu saja, harus YYYY-MM-DD valid dan belum lewat
    (hari ini jamnya juga belum lewat). Jam harus JJ:MM valid,
    nama profil harus ada di Siluman (disimpan pakai nama
    persisnya). rangkaian masuk/gas/turu disimpan di jadwal;
    kosong = masuk (jadwal lama). Jadwal yang persis sama
    (termasuk rangkaiannya) ditolak biar tidak dobel.
    """
    rangkaian = normalisasi_rangkaian(rangkaian)
    if rangkaian is None or not rangkaian_ada(rangkaian):
        return False, ("Rangkaian %s tidak ada bro. Yang ada: "
                       "%s. Bikin baru: /buatrangkaian <nama>."
                       % (rangkaian,
                          ", ".join(daftar_rangkaian())))
    sekarang = sekarang or datetime.datetime.now()
    tanggal = None
    if tanggal_teks is not None:
        tanggal = validasi_tanggal(tanggal_teks)
        if tanggal is None:
            return False, ("Tanggalnya salah bro, format "
                           "YYYY-MM-DD tanggal beneran, "
                           "contoh 2026-12-15.")
        if tanggal < sekarang.strftime("%Y-%m-%d"):
            return False, ("Tanggal %s sudah lewat bro, jadwal "
                           "tanggal lewat tidak akan jalan. "
                           "Pilih tanggal hari ini atau "
                           "sesudahnya." % tanggal)
    jam = validasi_jam(jam_teks)
    if jam is None:
        return False, ("Jamnya salah bro, format JJ:MM jam "
                       "00-23 menit 00-59, contoh 04:16.")
    if (tanggal == sekarang.strftime("%Y-%m-%d")
            and jam < sekarang.strftime("%H:%M")):
        return False, ("Jam %s hari ini sudah lewat bro, "
                       "jadwalnya tidak akan jalan. Pilih jam "
                       "sesudahnya atau tanggal besok." % jam)
    nama_teks = str(nama_profil or "").strip()
    if not nama_teks:
        return False, "Nama profilnya kosong bro, cek /profil."
    try:
        state = load_state()
    except Exception as exc:
        return False, "Gagal baca daftar profil: %s" % exc
    profile, problem = find_profile(state["profiles"], nama_teks)
    if profile is None:
        return False, "Gagal: " + problem
    nama = str(profile.get("name"))
    kapan = ("%s %s" % (tanggal, jam) if tanggal
             else "%s tiap hari" % jam)
    if (tanggal, jam, nama, rangkaian) in \
            jadwal_valid(path=path):
        return False, ("Jadwal %s -> %s [rangkaian %s] sudah "
                       "ada bro, tidak ditambah dobel."
                       % (kapan, nama, rangkaian))
    data = load_jadwal_user(path)
    data["jadwal"].append((tanggal, jam, nama, rangkaian))
    save_jadwal_user(data, path)
    return True, ("🕐 Jadwal ditambah: %s -> %s "
                  "[rangkaian %s]" % (kapan, nama, rangkaian))


def hapus_jadwal_nomor(nomor, path=None, sekarang=None,
                       log_path=None, state_path=None):
    """Hapus jadwal nomor sekian dari daftar gabungan /jadwal.

    Jadwal sekali yang sudah lewat dipindah ke log-jadwal.txt
    dulu, biar nomornya cocok dengan daftar /jadwal. Jadwal
    tambahan dihapus dari jadwal-user.json. Jadwal bawaan
    disembunyikan persisten di file yang sama, jadi tetap hilang
    walau bot restart, tanpa edit bot.py.
    Kembalikan entri yang dihapus, atau None kalau nomor salah.
    """
    bersihkan_jadwal_lewat(sekarang=sekarang, path=path,
                           log_path=log_path, state_path=state_path)
    daftar = semua_jadwal(path)
    if nomor is None or nomor < 1 or nomor > len(daftar):
        return None
    entri = daftar[nomor - 1]
    data = load_jadwal_user(path)
    if entri["sumber"] == "tambahan":
        del data["jadwal"][entri["indeks_user"]]
    else:
        data["sembunyi_bawaan"].append(
            (entri["tanggal"], entri["jam"], entri["nama"],
             entri["rangkaian"]))
    save_jadwal_user(data, path)
    return entri


def do_tambahjadwal(tg, chat_id, arg):
    """Perintah tambah jadwal, bentuknya:

    /tambahjadwal JJ:MM Nama Profil              -> tiap hari
    /tambahjadwal YYYY-MM-DD JJ:MM Nama Profil   -> sekali
    Rangkaian boleh ditulis di depan (masuk/gas/turu) atau
    di belakang pakai kata rangkaian:
    /tambahjadwal gas 04:16 Moto g45
    /tambahjadwal 2026-12-15 04:16 Moto g45 rangkaian turu
    Tanpa rangkaian = masuk.
    """
    teks = str(arg or "").strip()
    rangkaian = RANGKAIAN_DEFAULT
    cocok = re.fullmatch(r"(.+?)\s+rangkaian\s+(\S+)", teks,
                         re.IGNORECASE)
    if cocok:
        pilihan = normalisasi_rangkaian(cocok.group(2))
        if pilihan is None or not cocok.group(2).strip() \
                or not rangkaian_ada(pilihan):
            tg.send_message(
                chat_id,
                "Rangkaian %s tidak ada bro. Yang ada: %s."
                % (cocok.group(2),
                   ", ".join(daftar_rangkaian())),
                reply_markup=main_menu_keyboard())
            return
        rangkaian = pilihan
        teks = cocok.group(1).strip()
    else:
        kata = teks.split(None, 1)
        if len(kata) == 2 and \
                kata[0].lower() in daftar_rangkaian():
            rangkaian = kata[0].lower()
            teks = kata[1].strip()
    bagian = teks.split(None, 2)
    tanggal = None
    if len(bagian) == 3 and re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}", bagian[0]):
        tanggal, jam, nama = bagian
    else:
        bagian = teks.split(None, 1)
        if len(bagian) < 2:
            tg.send_message(
                chat_id,
                "Formatnya /tambahjadwal JJ:MM Nama Profil bro "
                "(tiap hari), contoh: /tambahjadwal 04:16 "
                "Moto g45\n"
                "Sekali di tanggal tertentu: /tambahjadwal "
                "2026-12-15 04:16 Moto g45\n"
                "Pilih rangkaian: /tambahjadwal gas 04:16 "
                "Moto g45 (tanpa nama rangkaian = masuk)\n"
                "Atau pencet tombol ➕ Tambah Jadwal, bot tanya "
                "satu-satu.",
                reply_markup=main_menu_keyboard())
            return
        jam, nama = bagian
    ok, pesan = simpan_jadwal_baru(jam, nama, tanggal_teks=tanggal,
                                   rangkaian=rangkaian)
    tg.send_message(chat_id, pesan + ("\n\n" + format_jadwal()
                                      if ok else ""),
                    reply_markup=main_menu_keyboard())


def do_hapusjadwal(tg, chat_id, arg):
    """Perintah /hapusjadwal <nomor dari /jadwal>."""
    nomor = parse_number_choice(arg)
    if nomor is None:
        tg.send_message(
            chat_id,
            "Formatnya /hapusjadwal <nomor> bro, nomornya "
            "lihat di /jadwal. Contoh: /hapusjadwal 2",
            reply_markup=main_menu_keyboard())
        return
    entri = hapus_jadwal_nomor(nomor)
    if entri is None:
        tg.send_message(
            chat_id,
            "Nomor %d tidak ada di daftar jadwal bro. "
            "Lihat nomornya di /jadwal." % nomor,
            reply_markup=main_menu_keyboard())
        return
    kapan = ("%s %s" % (entri["tanggal"], entri["jam"])
             if entri["tanggal"] else "%s tiap hari" % entri["jam"])
    tg.send_message(
        chat_id,
        "🗑️ Jadwal dihapus: %s -> %s [rangkaian %s]\n\n%s"
        % (kapan, entri["nama"], entri["rangkaian"],
           format_jadwal()),
        reply_markup=main_menu_keyboard())


NAMA_HARI = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
              "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def label_tanggal(tanggal, hari_ini=None):
    """Label tombol tanggal: 'Hari ini Sen 14 Des 2026' dst."""
    hari_ini = hari_ini or datetime.date.today()
    if tanggal == hari_ini:
        awal = "Hari ini"
    elif tanggal == hari_ini + datetime.timedelta(days=1):
        awal = "Besok"
    else:
        awal = NAMA_HARI[tanggal.weekday()]
    return "%s %d %s %d" % (awal, tanggal.day,
                            NAMA_BULAN[tanggal.month - 1],
                            tanggal.year)


def pilihan_tanggal_keyboard(offset=0, hari_ini=None):
    """Pilihan tanggal yang bisa di-scroll (geser minggu/bulan).

    Baris pertama 🔁 Tiap Hari (jadwal tanpa tanggal). Lalu 7
    tanggal mulai hari_ini + offset hari, dua tombol per baris.
    Tombol ◀ ▶ geser 1 minggu / 1 bulan (offset tidak bisa
    mundur melewati hari ini, maks 1 tahun ke depan).
    """
    hari_ini = hari_ini or datetime.date.today()
    offset = max(0, min(int(offset or 0), 366))
    rows = [[{"text": "🔁 Tiap Hari (tanpa tanggal)",
              "callback_data": "jadwaltanggal:tiaphari"}]]
    tombol = []
    for i in range(offset, offset + 7):
        tanggal = hari_ini + datetime.timedelta(days=i)
        tombol.append({
            "text": "📅 " + label_tanggal(tanggal, hari_ini),
            "callback_data": "jadwaltanggal:" + tanggal.isoformat()})
    for i in range(0, len(tombol), 2):
        rows.append(tombol[i:i + 2])
    rows.append([
        {"text": "◀ 1 minggu", "callback_data": "jadwalscroll:-7"},
        {"text": "1 minggu ▶", "callback_data": "jadwalscroll:7"},
    ])
    rows.append([
        {"text": "◀ 1 bulan", "callback_data": "jadwalscroll:-30"},
        {"text": "1 bulan ▶", "callback_data": "jadwalscroll:30"},
    ])
    rows.append([{"text": "❌ Batal",
                  "callback_data": "aksi:bataljadwal"}])
    return {"inline_keyboard": rows}


def tampilkan_pilihan_tanggal(tg, chat_id, offset=0):
    """Tahap pertama ➕ Tambah Jadwal: pencet tanggalnya."""
    tg.send_message(
        chat_id,
        "➕ Tambah jadwal bro. Tanggalnya yang mana? Pencet "
        "tanggalnya, geser pakai tombol ◀ ▶, atau pencet "
        "🔁 Tiap Hari kalau jalan tiap hari.\n"
        "Bisa juga ketik tanggalnya YYYY-MM-DD, atau ketik "
        "tiap hari. Batal: ketik batal.",
        reply_markup=pilihan_tanggal_keyboard(offset))


def do_tambah_jadwal_mulai(tg, chat_id):
    """Tombol ➕ Tambah Jadwal: tanggal, jam, profil, rangkaian."""
    pending_edit_langkah.pop(chat_id, None)
    pending_tambah_jadwal[chat_id] = {"tahap": "tanggal",
                                      "offset": 0}
    tampilkan_pilihan_tanggal(tg, chat_id, 0)


def tampilkan_pilihan_profil_jadwal(tg, chat_id, jam,
                                    tanggal=None):
    """Sesudah jam valid: tombol pilihan nama profil."""
    try:
        state = load_state()
    except Exception as exc:
        pending_tambah_jadwal.pop(chat_id, None)
        tg.send_message(chat_id, "Gagal baca daftar profil: %s" % exc,
                        reply_markup=main_menu_keyboard())
        return
    rows = [[{"text": "👤 " + str(p.get("name")),
              "callback_data": "jadwalprofil:" + str(p.get("id"))}]
            for p in state["profiles"]]
    rows.append([{"text": "❌ Batal",
                  "callback_data": "aksi:bataljadwal"}])
    kapan = ("%s jam %s" % (tanggal, jam) if tanggal
             else "Tiap hari jam %s" % jam)
    tg.send_message(
        chat_id,
        "%s oke bro. Profilnya yang mana? Pencet tombolnya, "
        "atau ketik nama profilnya." % kapan,
        reply_markup={"inline_keyboard": rows})


def tampilkan_pilihan_rangkaian_jadwal(tg, chat_id, jam, nama,
                                       tanggal=None):
    """Sesudah profil dipilih: tanya rangkaian yang ada."""
    try:
        pastikan_file_langkah()
    except OSError:
        pass
    pending_tambah_jadwal[chat_id] = {
        "tahap": "rangkaian", "jam": jam, "nama": nama,
        "tanggal": tanggal}
    kapan = ("%s jam %s" % (tanggal, jam) if tanggal
             else "Tiap hari jam %s" % jam)
    tg.send_message(
        chat_id,
        "%s -> %s oke bro. Rangkaiannya yang mana? Pencet "
        "tombolnya (%s), atau ketik namanya."
        % (kapan, nama, ", ".join(daftar_rangkaian())),
        reply_markup=pilihan_rangkaian_keyboard(
            "jadwalrangkaian"))


def selesaikan_tambah_jadwal(tg, chat_id, jam, nama_atau_id,
                             pakai_id=False, tanggal=None,
                             rangkaian=None):
    """Profil dipilih -> tanya rangkaian; rangkaian terisi -> simpan."""
    pending_tambah_jadwal.pop(chat_id, None)
    nama = nama_atau_id
    if pakai_id:
        try:
            state = load_state()
        except Exception as exc:
            tg.send_message(chat_id,
                            "Gagal baca daftar profil: %s" % exc,
                            reply_markup=main_menu_keyboard())
            return
        profile = next((p for p in state["profiles"]
                        if str(p.get("id")) == str(nama_atau_id)),
                       None)
        if profile is None:
            tg.send_message(chat_id,
                            "Profil itu sudah tidak ada bro, "
                            "coba ➕ Tambah Jadwal lagi.",
                            reply_markup=main_menu_keyboard())
            return
        nama = str(profile.get("name"))
    if rangkaian is None:
        tampilkan_pilihan_rangkaian_jadwal(tg, chat_id, jam,
                                           nama, tanggal)
        return
    ok, pesan = simpan_jadwal_baru(jam, nama,
                                   tanggal_teks=tanggal,
                                   rangkaian=rangkaian)
    tg.send_message(chat_id, pesan + ("\n\n" + format_jadwal()
                                      if ok else ""),
                    reply_markup=main_menu_keyboard())


def handle_pending_tambah_jadwal(tg, chat_id, text):
    """Balasan user di tengah proses ➕ Tambah Jadwal.

    Kembalikan True kalau pesan ini bagian proses tambah jadwal
    (sudah ditangani), False kalau bukan.
    """
    pending = pending_tambah_jadwal.get(chat_id)
    if not pending:
        return False
    teks = str(text or "").strip()
    if teks.lower() in ("batal", "/batal"):
        pending_tambah_jadwal.pop(chat_id, None)
        tg.send_message(chat_id, "Oke bro, tambah jadwal dibatalkan.",
                        reply_markup=main_menu_keyboard())
        return True
    if teks.startswith("/") or teks.lower() == "menu":
        # Perintah lain: batalkan prosesnya, perintah tetap jalan.
        pending_tambah_jadwal.pop(chat_id, None)
        return False
    if pending.get("tahap") == "tanggal":
        # User ketik sendiri: "tiap hari" atau YYYY-MM-DD.
        if teks.lower() in ("tiap hari", "tiaphari", "harian"):
            tanggal = None
        else:
            tanggal = validasi_tanggal(teks)
            if tanggal is None:
                tg.send_message(
                    chat_id,
                    "Tanggalnya salah bro, pencet tombol "
                    "tanggalnya, atau ketik YYYY-MM-DD contoh "
                    "2026-12-15, atau ketik tiap hari. "
                    "Batal: ketik batal.")
                return True
            if tanggal < datetime.date.today().isoformat():
                tg.send_message(
                    chat_id,
                    "Tanggal %s sudah lewat bro, pilih hari "
                    "ini atau sesudahnya." % tanggal)
                return True
        pending_tambah_jadwal[chat_id] = {"tahap": "jam",
                                          "tanggal": tanggal}
        kapan = tanggal or "tiap hari"
        tg.send_message(
            chat_id,
            "Tanggal %s oke bro. Jam berapa? Ketik JJ:MM, "
            "contoh 04:16.\nBatal: ketik batal." % kapan)
        return True
    if pending.get("tahap") == "jam":
        jam = validasi_jam(teks)
        if jam is None:
            tg.send_message(
                chat_id,
                "Jamnya salah bro, ketik JJ:MM jam 00-23 menit "
                "00-59, contoh 04:16. Batal: ketik batal.")
            return True
        tanggal = pending.get("tanggal")
        pending_tambah_jadwal[chat_id] = {"tahap": "profil",
                                          "jam": jam,
                                          "tanggal": tanggal}
        tampilkan_pilihan_profil_jadwal(tg, chat_id, jam, tanggal)
        return True
    if pending.get("tahap") == "profil":
        # User ketik nama profil sendiri (bukan pencet tombol).
        selesaikan_tambah_jadwal(tg, chat_id, pending.get("jam"),
                                 teks,
                                 tanggal=pending.get("tanggal"))
        return True
    if pending.get("tahap") == "rangkaian":
        # User ketik nama rangkaian sendiri.
        rangkaian = normalisasi_rangkaian(teks)
        if rangkaian is None or not teks \
                or not rangkaian_ada(rangkaian):
            tg.send_message(
                chat_id,
                "Rangkaian %s tidak ada bro. Pencet tombolnya "
                "(%s), atau ketik namanya. Batal: ketik batal."
                % (teks, ", ".join(daftar_rangkaian())),
                reply_markup=pilihan_rangkaian_keyboard(
                    "jadwalrangkaian"))
            return True
        selesaikan_tambah_jadwal(
            tg, chat_id, pending.get("jam"), pending.get("nama"),
            tanggal=pending.get("tanggal"), rangkaian=rangkaian)
        return True
    pending_tambah_jadwal.pop(chat_id, None)
    return False


def do_jadwal_set(tg, chat_id, aktif):
    set_jadwal_aktif(aktif)
    tg.send_message(chat_id, "🕐 Jadwal sekarang %s bro."
                    % ("NYALA" if aktif else "MATI"),
                    reply_markup=main_menu_keyboard())


def do_jadwal_toggle(tg, chat_id):
    do_jadwal_set(tg, chat_id, not jadwal_aktif())


def jalankan_jadwal(tg, owner_id, jam, nama_profil,
                    nama_rangkaian=RANGKAIAN_DEFAULT):
    """Satu jadwal: ganti profil, cek aktif, baru rangkaian.

    Rangkaian yang jalan sesuai pilihan jadwal itu
    (masuk/gas/turu; jadwal lama tanpa pilihan = masuk).
    Gagal di tahap mana pun = lapor ke owner, rangkaian TIDAK
    dilanjutkan. Screenshot bukti dikirim _do_rangkaian_isi.
    """
    nama_rangkaian = (normalisasi_rangkaian(nama_rangkaian)
                      or RANGKAIAN_DEFAULT)
    if not aksi_lock.acquire(blocking=False):
        tg.send_message(owner_id, "🕐 Jadwal %s %s [rangkaian "
                        "%s] dilewati bro, rangkaian/manual "
                        "lain lagi jalan."
                        % (jam, nama_profil, nama_rangkaian))
        return False
    # Daftarkan event stop dari awal, jadi /stop yang masuk
    # selagi ganti profil pun menghentikan sebelum rangkaian.
    stop_event = threading.Event()
    _daftar_rangkaian_aktif(stop_event, nama_rangkaian, owner_id,
                            "jadwal")
    try:
        tg.send_message(owner_id, "🕐 Jadwal %s: ganti ke %s "
                        "[rangkaian %s]..."
                        % (jam, nama_profil, nama_rangkaian))
        try:
            state = load_state()
            profile, problem = find_profile(state["profiles"],
                                            nama_profil)
            if profile is None:
                raise RuntimeError(problem)
            if not switch_lock.acquire(blocking=False):
                raise RuntimeError("ganti profil lain lagi jalan")
            try:
                switch_profile(profile)
            finally:
                switch_lock.release()
            aktif_id = load_state().get("assignments", {}).get(
                WORXSPACE_PKG)
            if str(aktif_id) != str(profile.get("id")):
                raise RuntimeError(
                    "profil aktif tidak cocok sesudah ganti "
                    "(aktif=%s, tujuan=%s)" % (aktif_id,
                                               profile.get("id")))
        except Exception as exc:
            tg.send_message(owner_id, "🕐 Jadwal %s GAGAL ganti "
                            "profil: %s. Rangkaian tidak "
                            "dilanjutkan." % (jam, exc))
            return False
        tg.send_message(owner_id, "👤 Profil %s aktif, rangkaian "
                        "%s jalan..."
                        % (profile.get("name"), nama_rangkaian))
        hasil = _do_rangkaian_isi(
            tg, owner_id, nama_rangkaian=nama_rangkaian,
            stop_event=stop_event, sumber="jadwal")
        # Log jadwal jujur: cuma selesai penuh yang "jalan",
        # berhenti/gagal masuk log gagal/dilewati.
        return bool(hasil and hasil.get("status") == "selesai")
    finally:
        _hapus_rangkaian_aktif(stop_event)
        aksi_lock.release()


def cek_jadwal_sekali(tg, owner_id, sekarang=None, path=None,
                      user_path=None, log_path=None):
    """Cek satu kali. Kembalikan daftar kunci jadwal yang jalan.

    Jadwal yang dicek gabungan bawaan + tambahan user dari
    jadwal-user.json. Jadwal tanpa tanggal jalan tiap hari
    dan tetap di daftar aktif. Jadwal bertanggal cuma jalan
    di tanggal itu saja; yang sudah lewat atau sudah jalan
    dipindah ke log-jadwal.txt (tanggal jam profil hasil)
    dan dihapus dari daftar aktif, jadi tidak nyangkut di
    /jadwal. Kunci anti dobel tanggal+jam+nama+rangkaian
    (rangkaian masuk pakai kunci lama), jadi jadwal tambahan
    yang sama persis dengan bawaan pun cuma jalan sekali di
    menit itu, sedangkan rangkaian berbeda di jam/profil sama
    tetap masing-masing jalan.
    """
    sekarang = sekarang or datetime.datetime.now()
    # Yang sudah lewat dibersihkan dulu, walau jadwal lagi
    # mati: jadwal bertanggal yang jamnya kelewat memang
    # tidak akan jalan lagi, tempatnya di log.
    bersihkan_jadwal_lewat(sekarang=sekarang, path=user_path,
                           log_path=log_path, state_path=path)
    state = load_jadwal_state(path)
    if not state["aktif"]:
        return []
    jam_ini = sekarang.strftime("%H:%M")
    hari_ini = sekarang.strftime("%Y-%m-%d")
    jalan = []
    for tanggal, jam, nama, rangkaian in \
            jadwal_valid(path=user_path):
        if jam != jam_ini:
            continue
        if tanggal is not None and tanggal != hari_ini:
            continue  # bukan tanggalnya
        kunci = "%s %s|%s" % (hari_ini, jam, nama)
        if tanggal is not None:
            kunci += "|sekali"
        if rangkaian != RANGKAIAN_DEFAULT:
            kunci += "|" + rangkaian
        if kunci in state["terakhir"]:
            # Sudah jalan menit ini (anti dobel). Kalau entri
            # bertanggalnya masih nyangkut, pindah ke log.
            pindah_jadwal_ke_log(tanggal, jam, nama, "sudah jalan",
                                 path=user_path, log_path=log_path,
                                 rangkaian=rangkaian)
            continue
        state["terakhir"].append(kunci)
        save_jadwal_state(state, path)  # catat DULU sebelum jalan
        try:
            berhasil = jalankan_jadwal(tg, owner_id, jam, nama,
                                       nama_rangkaian=rangkaian)
        except Exception:
            pindah_jadwal_ke_log(tanggal, jam, nama,
                                 "gagal/dilewati", path=user_path,
                                 log_path=log_path,
                                 rangkaian=rangkaian)
            raise
        # Jadwal sekali yang barusan jalan langsung pindah ke
        # log, tidak nunggu lewat. Harian tetap di daftar.
        pindah_jadwal_ke_log(
            tanggal, jam, nama,
            "jalan" if berhasil else "gagal/dilewati",
            path=user_path, log_path=log_path,
            rangkaian=rangkaian)
        jalan.append(kunci)
    return jalan


def thread_jadwal(tg, owner_id):
    """Penjaga jam: cek tiap 20 detik, selamanya (daemon)."""
    while True:
        time.sleep(20)
        try:
            cek_jadwal_sekali(tg, owner_id)
        except Exception as exc:
            print("Cek jadwal gagal: %s" % exc, flush=True)


def do_izin(tg, chat_id):
    """Cadangan: izinkan ulang semua izin Worxspace sekarang.

    Normalnya izin sudah otomatis diizinkan tiap bot membuka
    Worxspace (lihat open_worxspace), perintah ini cuma buat
    jaga-jaga kalau masih ada dialog izin yang nyangkut.
    """
    tg.send_message(chat_id, "Lagi izinkan semua izin Worxspace...")
    wake_screen()
    grant_all_permissions()
    pesan = ("Selesai bro, semua izin Worxspace sudah "
             "diizinkan. Biasanya ini otomatis tiap bot "
             "membuka aplikasinya, jadi kamu tidak perlu "
             "pencet ini.\n"
             "Kalau masih minta akses semua file, izinkan "
             "manual sekali di Pengaturan ya, itu izin "
             "khusus Android yang kadang tidak bisa "
             "dipaksa bot.")
    try:
        tg.send_photo(chat_id, screenshot_bytes(), pesan)
    except Exception as exc:
        tg.send_message(chat_id, pesan
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def do_presensi(tg, chat_id):
    """Pencet menu presensi + screenshot + menu kontrol lagi."""
    tg.send_message(chat_id, "Lagi pencet tombol presensi...")
    wake_screen()
    x, y = press_presensi()
    time.sleep(get_screenshot_delay())
    caption = "Tombol presensi dipencet di (%d, %d). Ini hasilnya." % (x, y)
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:  # screenshot gagal, tap tetap sudah jalan
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def do_masukpres(tg, chat_id):
    """Pencet tombol Absen di layar presensi + screenshot + menu kontrol."""
    tg.send_message(chat_id, "Lagi pencet tombol Masuk presensi...")
    wake_screen()
    x, y = press_masukpres()
    time.sleep(get_screenshot_delay())
    caption = ("Tombol Masuk presensi dipencet di (%d, %d). "
               "Ini hasilnya." % (x, y))
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:  # screenshot gagal, tap tetap sudah jalan
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def do_laporan(tg, chat_id):
    """Pencet tombol Laporan + screenshot + menu kontrol lagi."""
    tg.send_message(chat_id, "Lagi pencet tombol Laporan...")
    wake_screen()
    grant_all_permissions()  # izin file/kamera otomatis
    x, y = press_laporan()
    time.sleep(get_screenshot_delay())
    caption = "Tombol Laporan dipencet di (%d, %d). Ini hasilnya." % (x, y)
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:  # screenshot gagal, tap tetap sudah jalan
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def do_addlaporan(tg, chat_id):
    """Pencet tombol Add Laporan + screenshot + menu kontrol lagi."""
    tg.send_message(chat_id, "Lagi pencet tombol Add Laporan...")
    wake_screen()
    grant_all_permissions()  # izin file/kamera otomatis
    x, y = press_addlaporan()
    time.sleep(get_screenshot_delay())
    caption = ("Tombol Add Laporan dipencet di (%d, %d). "
               "Ini hasilnya." % (x, y))
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:  # screenshot gagal, tap tetap sudah jalan
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def do_cekpoin(tg, chat_id):
    """Pencet tombol Cek Poin + screenshot + menu kontrol lagi."""
    tg.send_message(chat_id, "Lagi pencet tombol Cek Poin...")
    wake_screen()
    x, y = press_cekpoin()
    time.sleep(get_screenshot_delay())
    caption = "Tombol Cek Poin dipencet di (%d, %d). Ini hasilnya." % (x, y)
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:  # screenshot gagal, tap tetap sudah jalan
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def do_back(tg, chat_id):
    """Tekan Back Android + screenshot."""
    tg.send_message(chat_id, "Lagi pencet Back...")
    wake_screen()
    press_back()
    time.sleep(3)
    caption = "Tombol Back dipencet. Ini hasilnya."
    try:
        tg.send_photo(chat_id, screenshot_bytes(), caption)
    except Exception as exc:  # screenshot gagal, Back tetap sudah jalan
        tg.send_message(chat_id, caption
                        + "\nScreenshot gagal: %s" % exc)
    show_control_menu(tg, chat_id)


def show_ganti_choices(tg, chat_id):
    state = load_state()
    active_id = state.get("assignments", {}).get(WORXSPACE_PKG)
    counts = {}
    for profile in state["profiles"]:
        _src, _legacy, count = bundle_source(profile["id"])
        counts[str(profile["id"])] = count
    text, keyboard, ids = profile_choice_data(
        state["profiles"], active_id, counts)
    last_choices[chat_id] = ids
    last_tandai.pop(chat_id, None)
    # Baris terakhir [Back Menu] buat kembali ke menu utama.
    keyboard["inline_keyboard"].append(
        [{"text": "⬅️ Back Menu", "callback_data": "menu:utama"}])
    tg.send_message(chat_id, text, reply_markup=keyboard)


def show_delay_choices(tg, chat_id):
    """Tampilkan lama tunggu sekarang + tombol pilihan detik."""
    current = get_screenshot_delay()
    tg.send_message(
        chat_id,
        "Lama tunggu sebelum screenshot sekarang %d detik.\n"
        "Pencet tombol buat ganti:" % current,
        reply_markup=delay_menu_keyboard(current))


# Tombol inline dipencet user (tombol nama profil, Presensi,
# Absen, Back, pilihan delay). Isi tombol dibaca dari callback_data.
def handle_callback(tg, callback, before_restart=None):
    """Tombol inline profil dipencet. Owner sudah dicek di loop utama."""
    callback_id = callback.get("id")
    chat_id = ((callback.get("message") or {}).get("chat") or {}).get("id")
    data = str(callback.get("data") or "")
    if data.startswith("jadwalscroll:") or \
            data.startswith("jadwaltanggal:"):
        # Pilihan tanggal scroll di proses ➕ Tambah Jadwal.
        if chat_id is None:
            if callback_id:
                tg.answer_callback_query(callback_id,
                                         "Pilihan tidak dikenal.")
            return
        pending = pending_tambah_jadwal.get(chat_id) or {}
        if pending.get("tahap") != "tanggal":
            tg.answer_callback_query(
                callback_id, "Mulai lagi dari ➕ Tambah Jadwal.")
            tg.send_message(chat_id,
                            "Proses tambah jadwalnya sudah lewat "
                            "bro, pencet ➕ Tambah Jadwal lagi.",
                            reply_markup=main_menu_keyboard())
            return
        if data.startswith("jadwalscroll:"):
            try:
                geser = int(data.split(":", 1)[1])
            except ValueError:
                geser = 0
            offset = max(0, min(int(pending.get("offset") or 0)
                                + geser, 366))
            pending_tambah_jadwal[chat_id] = {
                "tahap": "tanggal", "offset": offset}
            tg.answer_callback_query(callback_id, "Geser tanggal...")
            tampilkan_pilihan_tanggal(tg, chat_id, offset)
            return
        pilihan = data.split(":", 1)[1]
        tanggal = None if pilihan == "tiaphari" \
            else validasi_tanggal(pilihan)
        if pilihan != "tiaphari" and (
                tanggal is None or tanggal
                < datetime.date.today().isoformat()):
            tg.answer_callback_query(
                callback_id, "Tanggal itu sudah lewat bro.")
            tampilkan_pilihan_tanggal(
                tg, chat_id, int(pending.get("offset") or 0))
            return
        pending_tambah_jadwal[chat_id] = {"tahap": "jam",
                                          "tanggal": tanggal}
        tg.answer_callback_query(
            callback_id,
            "Tiap hari dipilih..." if tanggal is None
            else "Tanggal %s dipilih..." % tanggal)
        tg.send_message(
            chat_id,
            "%s oke bro. Jam berapa? Ketik JJ:MM, contoh "
            "04:16.\nBatal: ketik batal."
            % ("Tiap hari" if tanggal is None
               else "Tanggal " + tanggal))
        return
    if data.startswith("rangkaian:") or \
            data.startswith("jadwalrangkaian:"):
        # Pilihan masuk/gas/turu: jalan manual, atau tahap
        # terakhir tambah jadwal.
        if chat_id is None:
            if callback_id:
                tg.answer_callback_query(callback_id,
                                         "Pilihan tidak dikenal.")
            return
        pilihan = normalisasi_rangkaian(data.split(":", 1)[1])
        if pilihan is None or not data.split(":", 1)[1].strip() \
                or not rangkaian_ada(pilihan):
            tg.answer_callback_query(
                callback_id, "Rangkaian tidak dikenal.")
            return
        if data.startswith("jadwalrangkaian:"):
            pending = pending_tambah_jadwal.get(chat_id) or {}
            if pending.get("tahap") != "rangkaian" or \
                    not pending.get("jam"):
                tg.answer_callback_query(
                    callback_id,
                    "Mulai lagi dari ➕ Tambah Jadwal.")
                tg.send_message(
                    chat_id,
                    "Proses tambah jadwalnya sudah lewat bro, "
                    "pencet ➕ Tambah Jadwal lagi.",
                    reply_markup=main_menu_keyboard())
                return
            tg.answer_callback_query(
                callback_id, "Rangkaian %s dipilih..." % pilihan)
            selesaikan_tambah_jadwal(
                tg, chat_id, pending["jam"], pending.get("nama"),
                tanggal=pending.get("tanggal"),
                rangkaian=pilihan)
            return
        tg.answer_callback_query(
            callback_id, "▶️ Rangkaian %s..." % pilihan)
        do_rangkaian(tg, chat_id, nama_rangkaian=pilihan)
        return
    if data.startswith("simpanuser:") or \
            data.startswith("timpabundle:"):
        if chat_id is None:
            if callback_id:
                tg.answer_callback_query(
                    callback_id, "Pilihan tidak dikenal.")
            return
        tg.answer_callback_query(callback_id, "💾 Simpan bundle...")
        do_simpanuser(tg, chat_id, data.split(":", 1)[1],
                      paksa=data.startswith("timpabundle:"))
        return
    if data.startswith("hapusrangkaian:"):
        if chat_id is None:
            if callback_id:
                tg.answer_callback_query(
                    callback_id, "Pilihan tidak dikenal.")
            return
        nama = data.split(":", 1)[1]
        try:
            _ok, pesan = hapus_rangkaian(nama)
        except OSError as exc:
            pesan = "Hapus rangkaian %s gagal: %s" % (nama, exc)
        tg.answer_callback_query(callback_id, "Hapus rangkaian...")
        tg.send_message(chat_id, pesan,
                        reply_markup=main_menu_keyboard())
        return
    if data.startswith("jadwalprofil:"):
        # Tombol pilihan profil di proses ➕ Tambah Jadwal.
        if chat_id is None:
            if callback_id:
                tg.answer_callback_query(callback_id,
                                         "Pilihan tidak dikenal.")
            return
        pending = pending_tambah_jadwal.get(chat_id) or {}
        if pending.get("tahap") != "profil" or not pending.get("jam"):
            tg.answer_callback_query(callback_id,
                                     "Mulai lagi dari ➕ Tambah Jadwal.")
            tg.send_message(chat_id,
                            "Proses tambah jadwalnya sudah lewat "
                            "bro, pencet ➕ Tambah Jadwal lagi.",
                            reply_markup=main_menu_keyboard())
            return
        tg.answer_callback_query(callback_id, "Profil dipilih...")
        selesaikan_tambah_jadwal(tg, chat_id, pending["jam"],
                                 data.split(":", 1)[1],
                                 pakai_id=True,
                                 tanggal=pending.get("tanggal"))
        return
    if data.startswith("menu:") or data.startswith("aksi:"):
        if chat_id is None:
            if callback_id:
                tg.answer_callback_query(callback_id,
                                         "Pilihan tidak dikenal.")
            return
        # Pindah tampilan menu.
        if data == "menu:utama":
            tg.answer_callback_query(callback_id, "Menu utama.")
            show_main_menu(tg, chat_id)
            return
        if data == "menu:kontrol":
            tg.answer_callback_query(callback_id, "Kontrol Aplikasi.")
            show_control_menu(tg, chat_id)
            return
        if data == "menu:ganti":
            tg.answer_callback_query(callback_id, "👤 Ganti Profil.")
            show_ganti_choices(tg, chat_id)
            return
        if data == "aksi:stoprangkaian":
            tg.answer_callback_query(callback_id,
                                     "⏹️ Batalkan...")
            minta_batalkan(tg, chat_id)
            return
        if data == "aksi:tambahjadwal":
            tg.answer_callback_query(callback_id, "➕ Tambah Jadwal...")
            do_tambah_jadwal_mulai(tg, chat_id)
            return
        if data == "aksi:batalrangkaian":
            pending_tambah_jadwal.pop(chat_id, None)
            tg.answer_callback_query(callback_id, "Dibatalkan.")
            tg.send_message(chat_id, "Oke bro, dibatalkan.",
                            reply_markup=main_menu_keyboard())
            return
        if data == "aksi:bataljadwal":
            pending_tambah_jadwal.pop(chat_id, None)
            tg.answer_callback_query(callback_id, "Dibatalkan.")
            tg.send_message(chat_id,
                            "Oke bro, tambah jadwal dibatalkan.",
                            reply_markup=main_menu_keyboard())
            return
        if data == "aksi:updateonline":
            tg.answer_callback_query(callback_id, "🔄 Update Online...")
            do_update_online(tg, chat_id,
                             before_restart=before_restart)
            return
        # Tombol kontrol aplikasi: aksi sama seperti perintah teks,
        # sesudahnya menu kontrol tampil lagi (di dalam do_*).
        aksi = {
            "aksi:buka": ("Buka Worxspace...", do_buka),
            "aksi:masuk": ("Pencet Masuk...", do_masuk),
            "aksi:pres": ("Pencet Pres...", do_presensi),
            "aksi:absen": ("Pencet Absen...", do_masukpres),
            "aksi:laporan": ("Pencet Laporan...", do_laporan),
            "aksi:addlaporan": ("Pencet Add Laporan...", do_addlaporan),
            "aksi:cekpoin": ("Pencet Cek Poin...", do_cekpoin),
            "aksi:screenshot": ("📸 Screenshot...", do_screenshot),
            "aksi:ocr": ("Baca tulisan layar...", do_ocr),
            "aksi:struktur": ("Baca struktur layar...", do_struktur),
            "aksi:tandai": ("Tandai layar...", do_tandai),
            "aksi:rangkaian": ("▶️ Jalan Rangkaian...", do_rangkaian),
            "aksi:jadwal": ("🕐 Jadwal...", do_jadwal),
            "aksi:jadwaltoggle": ("⏸️ Jadwal Mati/Nyala...",
                                  do_jadwal_toggle),
            "aksi:izin": ("Izinkan semua izin...", do_izin),
            "aksi:delay": ("Atur delay...", show_delay_choices),
            "aksi:backhp": ("Back HP...", do_back),
        }.get(data)
        if aksi is None:
            tg.answer_callback_query(callback_id,
                                     "Pilihan tidak dikenal.")
            return
        tg.answer_callback_query(callback_id, aksi[0])
        if data in ("aksi:rangkaian", "aksi:jadwal",
                    "aksi:jadwaltoggle", "aksi:delay"):
            aksi[1](tg, chat_id)
        else:
            jalankan_aksi_async(
                tg, chat_id, aksi[0].rstrip("."),
                lambda tg2, chat2: aksi[1](tg2, chat2))
        return
    if data.startswith("delay:"):
        delay = parse_delay_callback(callback.get("data"))
        if chat_id is None or delay is None:
            if callback_id:
                tg.answer_callback_query(callback_id,
                                         "Pilihan tidak dikenal.")
            return
        set_screenshot_delay(delay)
        tg.answer_callback_query(
            callback_id, "Lama tunggu %d detik." % delay)
        tg.send_message(
            chat_id,
            "Lama tunggu sebelum screenshot sekarang %d detik." % delay)
        show_control_menu(tg, chat_id)
        return
    menu_action = parse_menu_callback(callback.get("data"))
    if menu_action is not None:
        if chat_id is None:
            if callback_id:
                tg.answer_callback_query(callback_id, "Pilihan tidak dikenal.")
            return
        tg.answer_callback_query(
            callback_id,
            {"pres": "Pencet presensi...",
             "laporan": "Pencet Laporan...",
             "addlaporan": "Pencet Add Laporan...",
             "cekpoin": "Pencet Cek Poin...",
             "masukpres": "Pencet Absen...",
             "back": "Pencet Back..."}[menu_action])
        if menu_action == "pres":
            do_presensi(tg, chat_id)
        elif menu_action == "laporan":
            do_laporan(tg, chat_id)
        elif menu_action == "addlaporan":
            do_addlaporan(tg, chat_id)
        elif menu_action == "cekpoin":
            do_cekpoin(tg, chat_id)
        elif menu_action == "masukpres":
            do_masukpres(tg, chat_id)
        else:
            do_back(tg, chat_id)
        return
    profile_id = parse_callback_data(callback.get("data"))
    if chat_id is None or profile_id is None:
        if callback_id:
            tg.answer_callback_query(callback_id, "Pilihan tidak dikenal.")
        return
    state = load_state()
    profile = next((p for p in state["profiles"]
                    if str(p.get("id")) == profile_id), None)
    if profile is None:
        tg.answer_callback_query(callback_id, "Profil tidak ditemukan.")
        tg.send_message(chat_id, "Gagal: profil itu sudah tidak ada, "
                                 "kirim /ganti lagi.")
        return
    tg.answer_callback_query(callback_id,
                             "Ganti ke %s..." % profile.get("name"))
    do_switch(tg, chat_id, profile)


# Perintah teks dari Telegram masuk ke sini. Tiap "if cmd == ..."
# adalah satu perintah. Perintah baru ditambah sebagai if baru
# sebelum baris terakhir "Perintah tidak dikenal".
# Balas angka saja (tanpa /) artinya pilih nomor dari daftar /ganti.
AKSI_ASYNC = frozenset((
    "tandai", "pencet", "tap", "tap%", "ocr", "struktur",
    "screenshot", "buka", "masuk", "pres", "absen", "ketik",
    "hapuskolom", "tahan",
    "masukpres", "laporan", "addlaporan", "cekpoin",
    "ocrangka", "izin", "back",
))


def handle_command(tg, chat_id, text, before_restart=None,
                   pengirim=None, owner_id=None,
                   dalam_thread=False):
    # Di tengah proses ➕ Tambah Jadwal, balasan user (jam / nama
    # profil / batal) ditangani dulu. Perintah / lain membatalkan
    # prosesnya lalu tetap dijalankan seperti biasa.
    if handle_pending_edit_langkah(tg, chat_id, text):
        return
    if handle_pending_tambah_jadwal(tg, chat_id, text):
        return
    # Tombol [Menu] persisten di kiri bawah chat mengirim teks
    # "Menu" biasa (bukan perintah /), tampilkan menu utama lagi.
    if (text or "").strip().lower() == "menu":
        show_main_menu(tg, chat_id)
        return
    cmd, arg = parse_command(text)
    if cmd in (None, ""):
        number = parse_number_choice(text)
        if number is not None:
            if last_tandai.get(chat_id):
                jalankan_aksi_async(
                    tg, chat_id, "pencet nomor tandai",
                    lambda tg2, chat2: do_tandai_pilih(
                        tg2, chat2, number))
                return
            ids = last_choices.get(chat_id)
            if not ids:
                tg.send_message(chat_id, "Belum ada daftar pilihan. "
                                         "Kirim /ganti atau /tandai "
                                         "dulu, baru balas angkanya.")
                return
            profile_id = resolve_number_choice(ids, number)
            if profile_id is None:
                tg.send_message(chat_id, "Nomor %d di luar daftar "
                                         "(1-%d). Kirim /ganti buat "
                                         "lihat daftarnya lagi."
                                         % (number, len(ids)))
                return
            state = load_state()
            profile = next((p for p in state["profiles"]
                            if str(p.get("id")) == profile_id), None)
            if profile is None:
                tg.send_message(chat_id, "Gagal: profil itu sudah tidak "
                                         "ada, kirim /ganti lagi.")
                return
            do_switch(tg, chat_id, profile)
            return
        show_main_menu(tg, chat_id)
        return
    if cmd in ("start", "menu"):
        show_main_menu(tg, chat_id)
        return
    if cmd in ("bantuan", "help"):
        tg.send_message(chat_id, BANTUAN,
                        reply_markup=main_menu_keyboard())
        return
    if pengirim is not None and owner_id is not None and \
            pengirim != owner_id and IZIN_PER_ORANG:
        boleh = IZIN_PER_ORANG.get(pengirim) or []
        if cmd not in boleh:
            tg.send_message(
                chat_id,
                "Perintah /%s tidak diizinkan buat kamu bro. "
                "Yang boleh: %s"
                % (cmd, ", ".join("/" + b for b in boleh)
                   or "(tidak ada)"))
            return
    if cmd in AKSI_ASYNC and not dalam_thread:
        jalankan_aksi_async(
            tg, chat_id, "/" + cmd,
            lambda tg2, chat2: handle_command(
                tg2, chat2, text, before_restart=before_restart,
                pengirim=pengirim, owner_id=owner_id,
                dalam_thread=True))
        return
    if cmd == "pasangmenu":
        if pasang_menu_perintah(tg, chat_id):
            tg.send_message(
                chat_id,
                "Tombol perintah / sudah dipasang bro. "
                "Lihat di kiri kolom pesan, pencet itu buat "
                "pilih perintah tanpa ngetik. Kalau belum "
                "muncul, keluar chat ini lalu masuk lagi.",
                reply_markup=main_menu_keyboard())
        else:
            tg.send_message(
                chat_id,
                "Pasang menu perintah gagal bro, coba lagi "
                "nanti. Perintah ketik manual tetap jalan.",
                reply_markup=main_menu_keyboard())
        return
    if cmd == "versi":
        tg.send_message(
            chat_id,
            "Versi bot rangkaian: %s bro.\n"
            "Tulisan ini juga tampil di /start, jadi habis "
            "Update Online kirim /versi buat buktiin versi "
            "baru sudah masuk." % VERSI_BOT,
            reply_markup=main_menu_keyboard())
        return
    if cmd in ("stop", "berhenti", "batal", "batalkan"):
        minta_batalkan(tg, chat_id)
        return
    if cmd == "izin":
        do_izin(tg, chat_id)
        return
    if cmd == "profil":
        state = load_state()
        active_id = state.get("assignments", {}).get(WORXSPACE_PKG)
        lines = ["Daftar profil Siluman:"]
        for profile in state["profiles"]:
            _src, _legacy, count = bundle_source(profile["id"])
            mark = " (aktif)" if profile["id"] == active_id else ""
            bendel = ("bendel %d file" % count) if count else "bendel kosong"
            lines.append("- %s%s, %s" % (profile.get("name"), mark, bendel))
        lines.append("\nGanti: /ganti <nama>")
        tg.send_message(chat_id, "\n".join(lines))
        return
    if cmd == "simpanuser":
        do_simpanuser(tg, chat_id, arg)
        return
    if cmd == "ganti":
        if not arg:
            show_ganti_choices(tg, chat_id)
            return
        state = load_state()
        profile, problem = find_profile(state["profiles"], arg)
        if profile is None:
            tg.send_message(chat_id, "Gagal: " + problem)
            return
        do_switch(tg, chat_id, profile)
        return
    if cmd == "buka":
        do_buka(tg, chat_id)
        return
    if cmd == "masuk":
        do_masuk(tg, chat_id)
        return
    if cmd == "pres":
        do_presensi(tg, chat_id)
        return
    if cmd in ("absen", "masukpres"):
        do_masukpres(tg, chat_id)
        return
    if cmd == "laporan":
        do_laporan(tg, chat_id)
        return
    if cmd == "addlaporan":
        do_addlaporan(tg, chat_id)
        return
    if cmd == "cekpoin":
        do_cekpoin(tg, chat_id)
        return
    if cmd == "back":
        do_back(tg, chat_id)
        return
    if cmd == "delay":
        show_delay_choices(tg, chat_id)
        return
    if cmd == "screenshot":
        do_screenshot(tg, chat_id)
        return
    if cmd == "ocr":
        # /ocr            -> baca semua tulisan di layar
        # /ocr Presensi   -> cari kata Presensi, KETEMU/TIDAK
        # /ocr tunggu Presensi -> nunggu kata itu muncul, maks 30 detik
        bagian = arg.split(None, 1)
        if bagian and bagian[0].lower() == "tunggu":
            kata = bagian[1].strip() if len(bagian) > 1 else ""
            if not kata:
                tg.send_message(
                    chat_id,
                    "Tulis kata yang ditunggu, contoh: "
                    "/ocr tunggu Presensi")
                return
            do_ocr_tunggu(tg, chat_id, kata)
            return
        do_ocr(tg, chat_id, arg.strip() or None)
        return
    if cmd == "struktur":
        # /struktur        -> daftar tombol/tulisan + titiknya
        # /struktur Masuk  -> cari tombol Masuk, KETEMU + titik
        do_struktur(tg, chat_id, arg.strip() or None)
        return
    if cmd == "pencet":
        # /pencet Masuk -> pencet tombol bernama Masuk pakai titik
        # dari struktur layar, bukan titik tetap.
        if not arg.strip():
            tg.send_message(
                chat_id,
                "Tulis nama tombolnya, contoh: /pencet Masuk\n"
                "Lihat nama tombol di layar pakai /struktur.")
            return
        do_pencet(tg, chat_id, arg.strip())
        return
    if cmd == "tahan":
        # /tahan <nomor> dari /tandai, atau /tahan <x> <y>.
        bagian = (arg or "").replace(",", " ").split()
        titik = None
        nama_titik = ""
        if len(bagian) == 1 and bagian[0].isdigit() and \
                last_tandai.get(chat_id):
            daftar = last_tandai.get(chat_id) or []
            nomor = int(bagian[0])
            if 1 <= nomor <= len(daftar):
                e = daftar[nomor - 1]
                titik = e["tengah"]
                nama_titik = 'nomor %d "%s"' % (
                    nomor, e.get("tulisan") or "(tanpa tulisan)")
        elif len(bagian) == 2:
            titik = parse_tap_arg(arg)
            if titik:
                nama_titik = "titik (%d, %d)" % titik
        if titik is None:
            tg.send_message(
                chat_id,
                "Format: /tahan <nomor> sesudah /tandai, "
                "atau /tahan <x> <y>.\n"
                "Contoh: /tahan 3  atau  /tahan 540 1200")
            return
        x, y = titik
        tg.send_message(
            chat_id, "Lagi klik 3x %s..." % nama_titik)
        wake_screen()
        cek_batal()
        run_su("input tap %d %d; input tap %d %d; "
               "input tap %d %d" % (x, y, x, y, x, y))
        time.sleep(get_screenshot_delay())
        try:
            tg.send_photo(
                chat_id, screenshot_bytes(),
                "Sudah diklik 3x %s bro. Ini hasilnya."
                % nama_titik)
        except Exception as exc:
            tg.send_message(
                chat_id,
                "Sudah diklik 3x %s bro.\n"
                "Screenshot gagal: %s" % (nama_titik, exc))
        show_main_menu(tg, chat_id)
        return
    if cmd == "hapuskolom":
        tg.send_message(chat_id, "Lagi hapus isi kolom teks...")
        wake_screen()
        try:
            hapus_isi_kolom()
        except Exception as exc:
            tg.send_message(chat_id, "Hapus kolom gagal: %s" % exc,
                            reply_markup=main_menu_keyboard())
            return
        time.sleep(get_screenshot_delay())
        try:
            tg.send_photo(chat_id, screenshot_bytes(),
                          "Isi kolom sudah dihapus bro.")
        except Exception as exc:
            tg.send_message(
                chat_id,
                "Isi kolom sudah dihapus bro.\n"
                "Screenshot gagal: %s" % exc)
        show_main_menu(tg, chat_id)
        return
    if cmd == "ketik":
        if not arg:
            tg.send_message(
                chat_id,
                "Format: /ketik <teks yang mau diisi>\n"
                "Contoh: /ketik Halo semua\n"
                "Bot cari kolom teks di layar, pencet, lalu "
                "ketik. Kalau kolomnya banyak, pencet dulu "
                "kolom tujuannya pakai /tandai atau /pencet, "
                "baru /ketik.")
            return
        tg.send_message(chat_id, "Lagi ketik ke kolom: %s" % arg)
        wake_screen()
        try:
            ketik_teks(arg)
        except Exception as exc:
            tg.send_message(chat_id, "Ketik gagal: %s" % exc,
                            reply_markup=main_menu_keyboard())
            return
        time.sleep(get_screenshot_delay())
        try:
            tg.send_photo(chat_id, screenshot_bytes(),
                          "Sudah diketik ke kolom bro: %s" % arg)
        except Exception as exc:
            tg.send_message(
                chat_id,
                "Sudah diketik bro: %s\nScreenshot gagal: %s"
                % (arg, exc))
        show_main_menu(tg, chat_id)
        return
    if cmd == "tap":
        # /tap 540 1845 -> pencet titik bebas itu.
        titik = parse_tap_arg(arg)
        if titik is None:
            tg.send_message(
                chat_id,
                "Formatnya /tap x y, contoh: /tap 540 1845\n"
                "x dan y angka 0-10000.")
            return
        do_tap(tg, chat_id, titik[0], titik[1])
        return
    if cmd in ("tap%", "tappersen"):
        # /tap% 50 62 -> pencet titik persen layar itu.
        persen = parse_persen_arg(arg)
        if persen is None:
            tg.send_message(
                chat_id,
                "Formatnya /tap% x y persen bro, contoh: "
                "/tap% 50 62\nx dan y persen 0-100.")
            return
        try:
            x, y = titik_persen(persen[0], persen[1])
        except Exception as exc:
            tg.send_message(chat_id,
                            "Baca ukuran layar gagal: %s" % exc)
            return
        do_tap(tg, chat_id, x, y)
        return
    if cmd == "tandai":
        # /tandai -> foto layar ditandai nomor, balas nomornya.
        do_tandai(tg, chat_id)
        return
    if cmd == "rangkaian":
        # /rangkaian -> tanya rangkaian dulu.
        # /rangkaian gas -> langsung jalan rangkaian gas
        # (nama sendiri juga bisa, asal sudah dibuat).
        pilihan = arg.strip().lower()
        if pilihan:
            do_rangkaian(tg, chat_id, nama_rangkaian=pilihan)
        else:
            do_rangkaian(tg, chat_id)
        return
    if cmd == "langkah":
        do_langkah(tg, chat_id, arg)
        return
    if cmd == "editlangkah":
        do_editlangkah_mulai(tg, chat_id, arg)
        return
    if cmd == "tambahlangkah":
        do_tambahlangkah(tg, chat_id, arg)
        return
    if cmd == "hapuslangkah":
        do_hapuslangkah(tg, chat_id, arg)
        return
    if cmd == "buatrangkaian":
        do_buatrangkaian(tg, chat_id, arg)
        return
    if cmd == "hapusrangkaian":
        do_hapusrangkaian(tg, chat_id, arg)
        return
    if cmd == "kirimlangkah":
        do_kirimlangkah(tg, chat_id, arg)
        return
    if cmd == "diagram":
        do_diagram(tg, chat_id, arg)
        return
    if cmd == "statushp":
        do_statushp(tg, chat_id)
        return
    if cmd == "layarmati":
        do_layarmati(tg, chat_id, arg)
        return
    if cmd in ("matilayar", "matikanlayar", "layaroff"):
        do_matilayar(tg, chat_id)
        return
    if cmd == "ocrangka":
        do_ocrangka(tg, chat_id)
        return
    if cmd == "logangka":
        do_logangka(tg, chat_id)
        return
    if cmd == "kalibrasi":
        do_kalibrasi(tg, chat_id)
        return
    if cmd == "pasangboot":
        do_pasangboot(tg, chat_id)
        return
    if cmd == "rollback":
        do_rollback(tg, chat_id, before_restart=before_restart)
        return
    if cmd == "jadwal":
        do_jadwal(tg, chat_id)
        return
    if cmd == "tambahjadwal":
        # /tambahjadwal 04:16 Moto g45 -> jadwal tambahan persisten.
        if arg.strip():
            do_tambahjadwal(tg, chat_id, arg)
        else:
            do_tambah_jadwal_mulai(tg, chat_id)
        return
    if cmd == "hapusjadwal":
        # /hapusjadwal 2 -> hapus nomor 2 dari daftar /jadwal.
        do_hapusjadwal(tg, chat_id, arg)
        return
    if cmd == "jadwalmati":
        do_jadwal_set(tg, chat_id, False)
        return
    if cmd == "jadwalnyala":
        do_jadwal_set(tg, chat_id, True)
        return
    if cmd == "update":
        tg.send_message(chat_id, "Kirim file bot.py baru sebagai dokumen "
                                 "(lampiran file, bukan foto) dengan "
                                 "caption /update. Atau pencet "
                                 "🔄 Update Online / /updateonline "
                                 "buat download dari update_url.")
        return
    if cmd == "updateonline":
        do_update_online(tg, chat_id, before_restart=before_restart)
        return
    tg.send_message(chat_id, "Perintah tidak dikenal.\n\n" + MENU,
                    reply_markup=main_menu_keyboard())


def data_is_update_online(callback):
    return str(callback.get("data") or "") == "aksi:updateonline"


# Satu pesan/tombol masuk dari Telegram. Di sinilah owner dicek:
# pengirim selain owner_id diabaikan total, tidak dibalas apa-apa.
def process_update(tg, owner_id, update, before_restart=None,
                   allowed_ids=None):
    """Proses satu update. Owner + controller tambahan dilayani."""
    callback = update.get("callback_query") or {}
    if callback:
        sender = (callback.get("from") or {}).get("id")
        if not is_controller(sender, owner_id, allowed_ids):
            if sender is not None:
                print("Tombol dari ID %s diabaikan (bukan owner)."
                      % sender, flush=True)
            return
        if str(callback.get("data") or "").startswith(
                ("simpanuser:", "timpabundle:")) and \
                sender != owner_id:
            chat_id = ((callback.get("message") or {})
                       .get("chat") or {}).get("id")
            if chat_id is not None:
                tg.send_message(chat_id,
                                "Simpan bundle hanya boleh owner.")
            return
        if data_is_update_online(callback) and sender != owner_id:
            chat_id = ((callback.get("message") or {})
                       .get("chat") or {}).get("id")
            if chat_id is not None:
                tg.send_message(chat_id,
                                "Update bot hanya boleh owner.")
            return
        try:
            handle_callback(tg, callback,
                            before_restart=before_restart)
        except Exception as exc:
            print("Callback gagal: %s" % exc, flush=True)
            chat_id = ((callback.get("message") or {})
                       .get("chat") or {}).get("id")
            if chat_id is not None:
                try:
                    tg.send_message(chat_id, "Gagal: %s" % exc)
                except Exception:
                    pass
        return
    message = update.get("message") or {}
    sender = (message.get("from") or {}).get("id")
    chat_id = (message.get("chat") or {}).get("id")
    text = message.get("text") or ""
    if not is_controller(sender, owner_id, allowed_ids):
        if sender is not None:
            print("Perintah dari ID %s diabaikan (bukan owner)."
                  % sender, flush=True)
        return
    if chat_id is None:
        return
    document = message.get("document") or {}
    try:
        if document and parse_command(
                message.get("caption") or "")[0] == "terimalangkah":
            if sender != owner_id:
                tg.send_message(chat_id, "Pasang file langkah "
                                         "hanya boleh owner.")
                return
            handle_terimalangkah_document(tg, chat_id, document)
            return
        if document and is_update_caption(message.get("caption")):
            if sender != owner_id:
                # Controller kedua boleh kontrol, tapi ganti kode bot
                # (/update) tetap hak owner saja.
                tg.send_message(chat_id,
                                "Update bot hanya boleh owner.")
                return
            handle_update_document(tg, chat_id, document,
                                   before_restart=before_restart)
            return
        if not text:
            return
        if parse_command(text)[0] in ("updateonline", "rollback",
                                      "simpanuser") \
                and sender != owner_id:
            tg.send_message(chat_id, "Update bot hanya boleh owner.")
            return
        handle_command(tg, chat_id, text,
                       before_restart=before_restart,
                       pengirim=sender, owner_id=owner_id)
    except Exception as exc:
        print("Perintah %r gagal: %s" % (text[:60], exc), flush=True)
        try:
            tg.send_message(chat_id, "Gagal: %s" % exc)
        except Exception:
            pass


def poll_once(tg, owner_id, offset, offset_path=OFFSET_PATH,
              allowed_ids=None):
    """Satu putaran getUpdates. Kembalikan offset berikutnya.

    Offset disimpan persisten sesudah tiap update selesai diproses.
    Untuk /update, offset disimpan lewat before_restart SEBELUM
    os.execv, jadi pesan update tidak diproses ulang sesudah restart
    (akar bug loop balasan "Update bot.py berhasil" berulang).
    """
    params = {"timeout": 30}
    if offset is not None:
        params["offset"] = offset
    updates = tg.call("getUpdates", params, timeout=45) or []
    for update in updates:
        next_offset = update["update_id"] + 1

        def save_before_restart(value=next_offset):
            save_offset(value, offset_path)

        try:
            process_update(tg, owner_id, update,
                           before_restart=save_before_restart,
                           allowed_ids=allowed_ids)
        finally:
            # Kalau /update restart via execv, baris ini tidak jalan di
            # proses lama — offset sudah disimpan before_restart.
            offset = next_offset
            save_offset(offset, offset_path)
    return offset


# Loop utama: bot hidup terus di Termux, nanya ke Telegram
# "ada pesan baru?" (getUpdates), proses, ulangi. Ctrl+C berhenti.
DAFTAR_PERINTAH_MENU = [
    ("start", "Menu utama 7 tombol"),
    ("bantuan", "Semua perintah, dikelompokkan"),
    ("batal", "Batalkan aksi/rangkaian yang jalan"),
    ("rangkaian", "Jalanin rangkaian (masuk/gas/turu/nama)"),
    ("langkah", "Lihat isi langkah rangkaian"),
    ("jadwal", "Lihat jadwal"),
    ("tambahjadwal", "Tambah jadwal"),
    ("ganti", "Ganti profil Siluman"),
    ("simpanuser", "Simpan login aktif jadi bundle profil"),
    ("profil", "Daftar profil"),
    ("screenshot", "Foto layar HP"),
    ("tandai", "Tandai tombol di layar pakai nomor"),
    ("pencet", "Pencet tombol pakai namanya"),
    ("tap", "Pencet titik x y"),
    ("ketik", "Ketik teks ke kolom di layar"),
    ("hapuskolom", "Hapus isi kolom teks di layar"),
    ("tahan", "Tahan lama titik/nomor tandai"),
    ("ocr", "Baca tulisan di layar"),
    ("struktur", "Baca daftar tombol di layar"),
    ("buka", "Buka Worxspace"),
    ("statushp", "Baterai, storage, RAM"),
    ("matilayar", "Matikan layar HP sekarang"),
    ("kalibrasi", "Ukuran layar + titik persen"),
    ("versi", "Versi bot"),
    ("updateonline", "Update bot dari GitHub"),
]


def pasang_menu_perintah(tg, chat_id=None):
    """Pasang tombol / di kiri kolom pesan + daftar perintah.

    Telegram: setMyCommands mengisi daftar yang muncul pas
    user mengetik / atau pencet tombol menu perintah, dan
    setChatMenuButton type=commands bikin tombol / itu
    tampil di kiri kolom pesan (menggantikan posisi emoji
    di chat bot ini). Gagal = dicatat, bot tetap jalan.
    """
    try:
        tg.call("setMyCommands", {
            "commands": json.dumps([
                {"command": nama, "description": ket}
                for nama, ket in DAFTAR_PERINTAH_MENU])})
        params = {"menu_button": json.dumps({"type": "commands"})}
        if chat_id is not None:
            params["chat_id"] = chat_id
        tg.call("setChatMenuButton", params)
        return True
    except Exception as exc:
        print("Pasang menu perintah gagal: %s" % exc, flush=True)
        return False


def main():
    cfg = load_config()
    global IZIN_PER_ORANG
    IZIN_PER_ORANG = cfg.get("izin") or {}
    # Baca lagi pilihan /delay dari delay.json tiap bot start.
    global screenshot_delay
    screenshot_delay = load_delay()
    tg = Telegram(cfg["bot_token"])
    me = tg.call("getMe")
    pasang_menu_perintah(tg)
    print("Bot rangkaian jalan: @%s versi %s. Owner-only %d. "
          "Jadwal %s: %s. Ctrl+C untuk berhenti."
          % (me.get("username", "?"), VERSI_BOT, cfg["owner_id"],
             "NYALA" if jadwal_aktif() else "MATI",
             jadwal_valid()), flush=True)
    threading.Thread(target=thread_jadwal,
                     args=(tg, cfg["owner_id"]),
                     daemon=True).start()
    threading.Thread(target=thread_notif,
                     args=(tg, cfg["owner_id"]),
                     daemon=True).start()
    offset = load_offset()
    first_start = offset is None
    while True:
        try:
            if first_start:
                # Belum ada offset tersimpan: lewati perintah lama yang
                # menumpuk, hanya layani yang masuk sesudah bot hidup.
                offset = drop_backlog(tg)
                first_start = False
            offset = poll_once(tg, cfg["owner_id"], offset,
                               allowed_ids=cfg.get("allowed_ids"))
        except Exception as exc:
            print("getUpdates gagal: %s (coba lagi 5 detik)" % exc,
                  flush=True)
            time.sleep(5)
            continue


if __name__ == "__main__":
    main()
