# ROEVER: paket sistem, media, dan dokumen

Paket ini dibangun dari paper *ROEVER: Low-Cost Modular and Scalable Micro-Hydropower from Recycled Materials with AIoT Predictive Maintenance* (SMA Negeri 1 Surakarta, 2026). Semua visual dihasilkan oleh skrip, jadi revisi cukup dengan mengubah konstanta lalu menjalankan ulang skripnya.

## Isi

| Folder / file | Isi |
|---|---|
| `web/` | Web app native (HTML, CSS, JS): `index.html` (landing), `login.html`, `app.html` (dasbor), `credits.html` |
| `paper/ROEVER_Full_Paper_Refined.docx/.pdf` | Paper refined: teks asli verbatim + 23 gambar baru (total 25), daftar isi, daftar gambar |
| `paper/..._REVIEW.docx/.pdf` | Sama, tetapi semua teks tambahan di-highlight kuning untuk dicek tim |
| `figures/out/` | 14 grafik (`c01`–`c14`) + 7 diagram (`d1`–`d7`), PNG 300 dpi |
| `renders/` + `web/assets/img/` | Render Blender: hero, exploded, array, runner, desa senja, recycle, ESP32, genset, turntable 72 frame, flythrough 150 frame |
| `video/ROEVER_showreel.mp4` | Showreel 16:9, ±57 detik |
| `video/ROEVER_ad.mp4` | Iklan vertikal 9:16 (Reels/TikTok/Shorts), ±19 detik |
| `video/ROEVER_profile.mp4` | Company profile 16:9, ±84 detik |
| `video/ROEVER_usecase.mp4` | Use case "sehari di desa" 16:9, ±57 detik |
| `deck/ROEVER_Presentasi.pptx/.pdf` | Presentasi 15 slide (transisi Morph) |
| `docs/ROEVER_Poster_A2.pdf/.png` | Poster A2 |
| `docs/ROEVER_Brosur_Trifold_A4.pdf/.png` | Brosur lipat tiga A4, 2 sisi |

## Konsep v2: Modular Hydro Battery (2026-11-11)

Bentuk baru berdasarkan tiga referensi video DIY: turbin submersible, Archimedes "attached", dan mini hydro dua baling-baling. Semua modul memakai generator bergaya "baterai" (tutup putih, cincin LED, terminal + kuning) dan konektor plug-and-play. Modul dipasang pada rail ber-stud seperti lego, bisa disusun **seri** (memanjang di saluran irigasi) atau **paralel** (melintang di sungai lebar), dan semuanya mengalir ke **hub pusat / command center** (rak baterai, inverter 220 V, gateway AIoT + LoRa, panel surya).

| Berkas | Isi |
|---|---|
| `blender/roever_v2.py` | Model parametrik pod submersible, modul attached, modul twin-prop, hub, rail lego, scene sungai lebar (6 pod paralel) dan saluran irigasi (7 modul campuran seri), animasi |
| `renders/v2/` | Still (pod, attached, twinprop, hub, lego, river_wide, canal) + sekuens (pod_turn, assembly, fly_wide, fly_canal) |
| `figures/make_v2_figures.py` → `figures/out/v2_*.png` | Kurva daya, skenario energi, skalabilitas per km, peta potensi ilustratif |
| `video/ROEVER_konsep_v2.mp4` | Video konsep ±78 detik |
| `web/` bagian `#v2` | Kartu modul, galeri scene, kalkulator seri/paralel, peta potensi (`web/v2-section.html`, `web/js/v2.js`, disisipkan oleh `tools/insert_v2.py`) |
| `web/js/zap.js` | Efek listrik kartun (pita zig-zag, crackle, outline, transisi pusaran), dipakai web dan video |

**Penting:** v2 adalah turbin **hidrokinetik**, yang memanfaatkan kecepatan arus, bukan tinggi jatuh air (head). Angka uji paper (205 W pada head 5 m, η 52,3%) berlaku untuk turbin Francis v1 dan **tidak** berlaku untuk v2. Semua angka v2 adalah skenario dari rumus P = ½·ρ·A·v³·Cp·η dengan Cp·η = 0,25:
- pod S (Ø 0,32 m) pada arus 1,2 m/s ≈ 17 W;
- pod L (Ø 0,6 m) pada arus 2 m/s ≈ 283 W;
- 1 km saluran dengan 250 pod S ≈ 3,5 kW atau ±83 kWh/hari (faktor susunan seri 0,8).

Perlu prototipe dan uji arus sebelum dipakai sebagai klaim.

## Video bahasa Inggris (light mode) & web 3D (2026-11-11)

- `video/ROEVER_{showreel,ad,profile,usecase,konsep_v2}_en.mp4`: versi bahasa Inggris dalam mode terang. Teks diterjemahkan dari `video/i18n/map_en.json` (ekstraksi: `video/i18n_extract.py`). Grafik Inggris dibuat oleh `figures/make_video_en_figs.py`, dan footage app terang ada di `video/footage_light/`. Antarmuka web app di footage tetap berbahasa Indonesia.
- Build ulang: `python video/make_compositions.py` lalu `python tools/render_video.py <nama>_en`.
- Web 3D: ikon clay-glossy dari Blender (`blender/icons3d.py` → `renders/icons/`) dipasang oleh `tools/apply_3d_web.py`, yang juga menambahkan tilt 3D kartu, objek paralaks di hero, dan ikon menu dasbor. Intro 3D ada di `web/js/intro.js` (`?intro` untuk memutar ulang), dan light mode di `web/js/theme.js`.

## Live

**https://roever-id.web.app** (Firebase Hosting, project `roever-id`). Deploy ulang: `firebase deploy --only hosting` dari folder ini (`firebase.json` → `public: web`).

Login memakai **Firebase Authentication** (`web/js/firebase-config.js`, SDK compat 10.12). Saat deploy pertama, provider Email/Password **belum aktif**, jadi login otomatis jatuh ke mode demo lokal. Untuk mengaktifkannya: Firebase Console → Authentication → Sign-in method → Email/Password → Enable. Setelah itu akun demo dibuat otomatis di Firebase saat pertama dipakai, dan pendaftaran baru tersimpan di Firebase. Peran (admin/operator/warga) masih disimpan di sisi klien. Untuk produksi, pakai custom claims atau Firestore + security rules.

## Menjalankan web app

Buka `web/index.html` langsung di Chrome/Edge (bisa dari `file://`, tanpa server). Three.js sudah disertakan di `web/vendor/`. Font dimuat dari Fontshare/Google Fonts, jadi tanpa internet tampilan memakai font cadangan.

Akun demo (atau klik tombol di halaman login):

| Peran | Email | Password | Akses |
|---|---|---|---|
| Admin | admin@roever.id | roever2026 | semua menu + pengguna & ambang proteksi |
| Operator | operator@roever.id | operator2026 | pemantauan, injeksi gangguan, LoRa, perawatan, ekspor |
| Warga | warga@roever.id | warga2026 | Mode Warga (status sederhana) + perencana lokasi |

**Fitur dasbor:** ringkasan dengan peta energi desa animasi, Modul & Digital Twin (model 3D dengan explode dan injeksi gangguan sumbatan/under-voltage/lonjakan arus → relai trip), Edge AI (probabilitas 4 kelas, matriks konfusi uji, jeda start-up), Jaringan LoRa (putuskan tautan → store-and-forward), Perawatan (indeks kesehatan, lepas modul), Perencana Lokasi (debit musiman → jumlah modul & biaya), Riwayat & Ekspor CSV, dan Pengaturan (ambang proteksi, peran pengguna).

**Penting:** login adalah mode demo tanpa backend. Akun disimpan di `localStorage` browser dengan hash PBKDF2. Data pembangkit berasal dari **simulasi digital twin** (`web/js/sim.js`) yang dikalibrasi ke angka uji paper, bukan data sensor langsung. Untuk produksi, ganti `auth.js` dengan backend (misalnya Firebase Auth) dan ganti `SIM.Module` dengan data dari gateway/Google Sheets.

## Build ulang

```bash
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$B" -b --factory-startup -P blender/roever_model.py -- renders hero exploded array runner turntable
"$B" -b --factory-startup -P blender/roever_model.py -- web/assets glb      # model web (lalu jalankan konversi base64 di bawah)
"$B" -b --factory-startup -P blender/scenes.py -- renders village recycle genset esp32 flythrough
python figures/make_figures.py            # grafik
python tools/render_diagrams.py           # diagram (figures/diagrams.html)
python tools/shoot.py figures/shots       # screenshot web untuk figur
python paper/build_paper.py [--review]; python tools/docx2pdf.py paper/*.docx
python deck/build_deck.py; python tools/pptx2pdf.py deck/ROEVER_Presentasi.pptx
python tools/print_docs.py                # poster + brosur
python tools/capture_app.py               # footage app untuk video
python video/make_compositions.py; python tools/render_video.py showreel|ad|profile|usecase
```

Konversi GLB → JS (agar web bisa dibuka dari `file://`): `python -c "import base64;open('web/assets/roever-glb.js','w').write('window.ROEVER_GLB=\"'+base64.b64encode(open('web/assets/roever.glb','rb').read()).decode()+'\";')"`

Model fisika sama di `web/js/sim.js` dan `figures/make_figures.py`: P = ρ·g·Q·H·η(Q,H), dengan η Gaussian asimetris (puncak 0,523 di H 5,0 m, Q 8 L/s → 205 W; suhu tunak beban penuh 57 °C).

## Yang perlu dicek tim sebelum dikirim

1. **Grafik bertanda [simulasi]** (c03–c06, c08, c09, c12, c14) berasal dari model, bukan pengukuran. Caption di paper sudah menyebutkannya. Bila tim punya data uji variasi Q–H, beban 25–100%, suhu, atau LoRa per jarak, ganti datanya di `make_figures.py`.
2. **Grafik kalibrasi (c13) adalah [ilustrasi]**: titik-titiknya contoh format. Ganti dengan data kalibrasi ROEVER-01 yang sebenarnya, atau hapus Gambar 3.6.
3. Puncak daya model 212 W pada Q ≈ 8,3 L/s, H ≈ 5,1 m (±3% di atas titik uji 205 W). Kurva η adalah pendekatan karakteristik Francis.
4. Biaya "material baru Rp10,0 jt" pada c11 diturunkan dari penghematan 35% (6,5 / 0,65).
5. Nama file PDF asli menyebut "SMA Negeri 5 Yogyakarta", tetapi sampul paper hanya mencantumkan SMA Negeri 1 Surakarta. Semua media mengikuti sampul paper.
6. "Desa Sumber Arus" di dasbor dan video use case adalah nama contoh.
7. Rich picture, peta jalan, dan pemetaan SDG 7/9/13 adalah interpretasi tim desain. Paper hanya menyebut "Affordable Energy 5.0".

## Kredit

Model ROEVER dibuat parametrik di Blender. Aset pendukung dari Sketchfab berlisensi CC-BY 4.0 (daftar lengkap: `blender/sketchfab/CREDITS.json` dan `web/credits.html`). Lainnya: three.js r147 (MIT), font Clash Display & Satoshi (Fontshare), JetBrains Mono (OFL). Musik video adalah synth buatan skrip (`tools/music.py`), bebas lisensi.
