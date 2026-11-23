"""Tulis 4 komposisi video (HTML) dari konfigurasi scene. python video/make_compositions.py"""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
HEAD = ('<!doctype html><html lang="id"><head><meta charset="utf-8"><title>{t}</title><link rel="stylesheet" href="video.css"></head>'
        '<body class="{cls}"><div id="stage"></div><script src="../web/js/zap.js"></script><script src="engine.js"></script><script>\nwindow.VIDEO={cfg};\nEngine.build();\n</script></body></html>')
FR = {"landing_hero": 60, "landing_scroll": 160, "login": 45, "app_overview": 90, "app_module": 150, "app_ai": 50,
      "app_lora": 100, "app_maint": 60, "app_plan": 60, "app_warga": 50}
def dev(clip, dur, **k): return dict(type="device", clip=clip, frames=FR[clip], fps=round(FR[clip] / dur, 2), dur=dur, **k)
TEAM = ["Ananda Akhtar Aryansyah Khasani", "Maheswara Nala Wisadewa", "Azra Daniswara Tyandaru", "Muhammad Rifat Abdullah",
        "Arham Zulfagar Probohudono", "Farand Aricalvaro Yunus"]
st = lambda v, u, l, d=0: dict(v=v, u=u, l=l, d=d)
V = {}
V["showreel"] = dict(w=1920, h=1080, fps=30, scenes=[
    dict(type="logo", dur=4.5, tag="Arus sungai jadi listrik. Dijaga oleh AI.", sub="Mikrohidro modular · Edge AI · LoRa", bolt=1),
    dict(type="title", dur=4.5, chip="Masalah", l1="85% listrik nasional", l2="masih dari energi fosil.", desc="Potensi air Indonesia baru dimanfaatkan ±6,4%, dan PLTMH desa masih dirawat secara manual."),
    dict(type="turntable", dur=7, chip="01 · Produk", l1="Turbin Francis vertikal,", l2="modular & daur ulang.", desc="Drum baja bekas, PVC sisa, dan besi siku bekas menjadi pembangkit 205 W per modul.", pills=["205 W / modul", "η 52,3%", "±60% daur ulang"], zap=1),
    dev("landing_scroll", 6.5, chip="02 · Web app", l1="Digital twin", l2="yang bisa disentuh.", desc="Landing page imersif dengan model 3D, efek air, dan simulasi modular interaktif.", pills=["three.js", "WebGL", "HTML · CSS · JS"]),
    dev("app_module", 8.5, side="left", chip="03 · Edge AI", l1="Gangguan terdeteksi", l2="sebelum merusak.", desc="Sumbatan sampah, under-voltage, dan lonjakan arus dikenali di ESP32, lalu relai memutus beban.", pills=["4 kelas", "12 ms", "akurasi 95,0%"]),
    dev("app_lora", 6.5, chip="04 · LoRa", l1="Tanpa sinyal seluler,", l2="data tetap sampai.", desc="Store-and-forward menyimpan data saat tautan putus, lalu mengirim ulang saat pulih.", pills=["≤ 3 km", "PDR 98,2%", "1,4 s"]),
    dict(type="stats", dur=6, chip="Hasil uji laboratorium", title="Diuji, bukan sekadar dijanjikan.", items=[st(205, "W", "daya maks / modul"), st(52.3, "%", "efisiensi total", 1), st(95, "%", "akurasi Edge AI", 1), st(98.2, "%", "PDR LoRa 3 km", 1)]),
    dict(type="fly", dur=7.5, chip="Use case", title="Tiga modul, satu desa menyala.", desc="Skenario penerapan: rumah dan lampu jalan dipasok dari arus sungai."),
    dev("app_warga", 5, side="left", chip="05 · Mode Warga", l1="Sederhana untuk", l2="semua warga.", desc="Status listrik desa dalam bahasa sehari-hari.", pills=["aman", "sedang ditangani"]),
    dict(type="logo", dur=5, tag="Energi terjangkau untuk desa 3T.", sub="Tim ROEVER · SMA Negeri 1 Surakarta · 2026"),
])
V["ad"] = dict(w=1080, h=1920, fps=30, scenes=[
    dict(type="title", dur=3.2, chip="Setiap malam", l1="Desa gelap?", l2="Sungai mengalir.", bolt=1),
    dict(type="image", dur=3, src="../web/assets/img/genset_diesel.webp", contain=1, chip="Hari ini", title="Genset BBM: mahal & berasap.", z0=1, z1=1.08, px=0),
    dict(type="turntable", dur=4, chip="ROEVER", l1="Listrik dari", l2="arus sungai.", pills=["205 W / modul", "Rp800 / kWh"], zap=1),
    dev("app_module", 4, chip="Edge AI", l1="AI menjaga", l2="24 jam.", pills=["tanpa internet", "relai otomatis"]),
    dict(type="stats", dur=3.6, chip="Hasil uji", title="Terbukti di lab.", items=[st(205, "W", "per modul"), st(800, "", "rupiah per kWh"), st(95, "%", "akurasi AI", 1), st(3, "km", "jangkauan LoRa")]),
    dict(type="logo", dur=3.4, tag="Arus sungai jadi listrik.", sub="Coba dasbor demo ROEVER"),
])
V["profile"] = dict(w=1920, h=1080, fps=30, scenes=[
    dict(type="logo", dur=5, tag="Company Profile", sub="Tim ROEVER · SMA Negeri 1 Surakarta", bolt=1),
    dict(type="title", dur=6, chip="Tentang kami", l1="Pelajar SMA", l2="untuk energi desa.", desc="Kami merancang pembangkit listrik tenaga mikrohidro modular berbiaya rendah, dengan perawatan prediktif berbasis AI untuk wilayah perdesaan dan 3T."),
    dict(type="title", dur=6, chip="Visi", l1="Listrik terjangkau,", l2="bersih, dan terpantau.", desc="Mendukung Affordable Energy 5.0 dan transisi energi dengan memanfaatkan potensi air yang baru ±6,4% digunakan."),
    dict(type="chart", dur=6.5, src="../figures/out/c01_bauran_pembangkit.png", chip="Masalah", l1="85% kapasitas", l2="masih fosil.", desc="91,58 GW dari 108 GW kapasitas pembangkit nasional (April 2026) berasal dari energi fosil."),
    dict(type="chart", dur=6.5, src="../figures/out/c02_potensi_air.png", chip="Peluang", l1="Potensi air", l2="belum tergarap.", desc="Potensi PLTM & PLTMH 19.385 MW, sementara pemanfaatan seluruh energi air baru 5.976 MW."),
    dict(type="image", dur=6.5, src="../web/assets/img/recycle_story.webp", contain=1, chip="Solusi", title="Drum bekas jadi pembangkit.", desc="±60% massa modul dari material daur ulang, hemat biaya ±35%.", z0=1, z1=1.06, px=0),
    dict(type="turntable", dur=7, chip="Produk", l1="ROEVER-01,", l2="modul vertikal.", desc="Turbin Francis vertikal dikopel langsung ke generator magnet permanen. Bisa dipasang paralel.", pills=["205 W", "220 V · 50 Hz", "lepas modul ±18 menit"], zap=1),
    dict(type="chart", dur=7, src="../figures/out/d2.png", chip="Teknologi", l1="AIoT", l2="empat lapisan.", desc="Sensor → ESP32 Edge AI → LoRa → gateway & dasbor. Proteksi tetap jalan tanpa internet."),
    dev("app_overview", 6.5, chip="Platform", l1="Satu dasbor", l2="untuk seluruh desa.", desc="Admin, operator, dan warga dengan tampilan sesuai peran.", pills=["digital twin 3D", "ekspor CSV", "Mode Warga"]),
    dict(type="stats", dur=6, chip="Hasil uji", title="Kinerja terukur.", items=[st(205, "W", "daya maks / modul"), st(52.3, "%", "efisiensi total", 1), st(95, "%", "akurasi Edge AI", 1), st(84.6, "%", "skor TAM", 1)]),
    dict(type="chart", dur=6.5, src="../figures/out/c11_ekonomi.png", chip="Ekonomi", l1="Rp800", l2="per kWh.", desc="Komponen Rp6,5 juta per modul, perawatan Rp500.000 per tahun, faktor kapasitas 80%, umur 10 tahun."),
    dict(type="steps", dur=8.5, chip="Peta jalan", title="Langkah berikutnya.", items=[["Uji lab", "Rig resirkulasi 1.000 L: selesai"], ["Uji lapangan", "Sungai & irigasi dengan debit musiman"], ["Uji ketahanan", "Material daur ulang & runner jangka panjang"], ["Pengendali beban", "ELC untuk menjaga frekuensi"], ["Dasbor warga", "Penyederhanaan tampilan"]]),
    dict(type="team", dur=7, chip="Tim", title="Orang di balik ROEVER.", names=TEAM, desc="SMA Negeri 1 Surakarta · 2026"),
    dict(type="logo", dur=5, tag="Arus sungai jadi listrik. Dijaga oleh AI.", sub="Tim ROEVER · SMA Negeri 1 Surakarta"),
])
V["usecase"] = dict(w=1920, h=1080, fps=30, scenes=[
    dict(type="title", dur=5, chip="Use case · skenario ilustratif", l1="Sehari di desa", l2="bersama ROEVER.", desc="Desa tepi sungai, 20 rumah tangga, belum terjangkau jaringan listrik.", bolt=1),
    dev("app_plan", 6, chip="08.00 · Survei lokasi", l1="Hitung modul", l2="dari head & debit.", desc="Perencana lokasi memperhitungkan debit musim hujan dan kemarau.", pills=["head bersih", "debit musiman", "biaya"]),
    dict(type="image", dur=5.5, src="../web/assets/img/roever_array.webp", contain=1, chip="10.00 · Pemasangan", title="Tiga modul paralel.", desc="Satu pipa header, terminal listrik standar, kapasitas mengikuti debit.", z0=1, z1=1.1, px=0),
    dict(type="fly", dur=7.5, chip="18.00 · Desa menyala", title="Rumah & lampu jalan menyala.", desc="Satu modul ±4,9 kWh per hari, setara 20 lampu LED 10 W selama 12 jam."),
    dev("app_overview", 6, chip="19.00 · Operator", l1="Semua modul", l2="terpantau.", desc="Daya, tegangan, frekuensi, dan suhu tiap modul tampil real-time.", pills=["3/3 modul", "NORMAL"]),
    dev("app_module", 8.5, side="left", chip="02.13 · Sumbatan sampah", l1="Edge AI mendeteksi,", l2="relai melindungi.", desc="Getaran naik dan putaran turun. Model di ESP32 mengenali sumbatan dalam hitungan detik.", pills=["peringatan otomatis", "relai trip"]),
    dev("app_lora", 6.5, chip="02.14 · Tanpa sinyal", l1="Data disimpan,", l2="dikirim ulang.", desc="Saat tautan LoRa putus, paket disimpan di memori perangkat lalu dikirim setelah pulih.", pills=["store-and-forward"]),
    dev("app_maint", 6, chip="07.00 · Perawatan", l1="Lepas satu modul,", l2="desa tetap menyala.", desc="Modul dilepas sekitar 18 menit tanpa menghentikan modul lainnya.", pills=["±18 menit", "2 modul tetap jalan"]),
    dev("app_warga", 5.5, side="left", chip="Sepanjang hari · Warga", l1="Status sederhana,", l2="mudah dipahami.", desc="Warga cukup melihat: listrik aman atau sedang ditangani.", pills=["Mode Warga"]),
    dict(type="logo", dur=5, tag="Air mengalir, desa menyala.", sub="ROEVER · skenario ilustratif"),
])

V["konsep_v2"] = dict(w=1920, h=1080, fps=30, scenes=[
    dict(type="logo", dur=4.5, tag="ROEVER v2 · Modular Hydro Battery", sub="Konsep pembangkit hidrokinetik plug-and-play"),
    dict(type="title", dur=4.8, swirl=1, chip="Konsep baru", l1="Pembangkit air", l2="seperti baterai.", desc="Modul generator dipasang, dicabut, dan disusun seri atau paralel. Hub pusat mengumpulkan listriknya."),
    dict(type="duo", dur=7.5, chip="Tiga bentuk modul", l1="Tenggelam di arus,", l2="atau menempel di saluran.", items=[
        dict(src="../renders/v2/v2_pod.png", t="Pod submersible", d="Duct berisi rotor ulir + generator kedap air di 'tutup baterai', pelampung di kedua sisi."),
        dict(src="../renders/v2/v2_attached.png", t="Modul attached", d="Turbin Archimedes dalam setengah drum, rangka dijepit ke tepi saluran, generator di atas air."),
        dict(src="../renders/v2/v2_twinprop.png", t="Modul twin-prop", d="Dua baling-baling aksial dalam bingkai, sabuk ke satu generator di atas dek.")]),
    dict(type="turntable", dur=6.5, dir="../renders/v2/v2_pod_turn", count=72, sfps=24, chip="Pod ROEVER", l1="Satu pod,", l2="satu sel energi.", desc="Cincin LED menyala saat modul memproduksi listrik. Terminal kuning = konektor plug-and-play kedap air.", pills=["rotor ulir", "IP68", "dok stud"], zap=1, zx=.62, zy=.45),
    dict(type="fly", dur=6, dir="../renders/v2/v2_assembly", count=120, chip="Bongkar-pasang", title="Klik ke rail, langsung menyala.", desc="Rail ber-stud seperti lego: modul ditambah atau dicabut tanpa mematikan yang lain."),
    dict(type="wiring", dur=8, swirl=1, chip="Plug and play", l1="Seri atau paralel,", l2="tinggal colok."),
    dict(type="image", dur=5.5, src="../renders/v2/v2_hub.png", contain=1, chip="Hub pusat · command center", title="Semua listrik terkumpul di sini.", desc="Rak baterai, inverter 220 V, dan gateway AIoT + LoRa untuk memantau setiap modul.", z0=1, z1=1.06, px=0),
    dict(type="fly", dur=7, dir="../renders/v2/v2_fly_wide", count=180, chip="Sungai lebar · paralel", title="6 pod berjajar melintang sungai.", desc="Digantung di kabel bentang, kabel daya menuju hub di tepi sungai."),
    dict(type="fly", dur=7, dir="../renders/v2/v2_fly_canal", count=180, chip="Saluran irigasi · seri", title="Pod tersusun memanjang.", desc="Setiap 4 m satu pod; kabel berantai ke hub di ujung saluran."),
    dict(type="chart", dur=6.5, src="../figures/out/v2_scenarios.png", chip="Skenario energi", l1="Kecil per modul,", l2="besar bila dijumlah.", desc="Rumus hidrokinetik P = ½·ρ·A·v³·Cp·η dengan Cp·η 0,25. Angka skenario, belum diuji."),
    dict(type="potmap", dur=9.5, swirl=1, chip="Bila semua titik terpasang", l1="Setiap aliran", l2="jadi pembangkit.", note="*ilustrasi: pod L 283 W per titik sungai (6 pod), pod S 17 W per titik saluran (25 pod/100 m) · 2 kWh/rumah/hari"),
    dict(type="stats", dur=6, chip="Angka skenario", title="Potensi per modul & per km.", items=[st(17.4, "W", "pod S · arus 1,2 m/s", 1), st(283, "W", "pod L · arus 2,0 m/s"), st(3.5, "kW", "per km saluran (250 pod)", 1), st(83, "kWh", "per hari per km saluran")]),
    dict(type="logo", dur=5, tag="Air mengalir, listrik terkumpul.", sub="ROEVER v2 · konsep · angka skenario hidrokinetik"),
])
# ---------- versi bahasa Inggris, light mode ----------
import copy
EN = json.load(open("i18n/map_en.json", encoding="utf-8"))
EN_FIG = {"c01_bauran_pembangkit.png": "c01_bauran_pembangkit_en.png", "c02_potensi_air.png": "c02_potensi_air_en.png",
          "c11_ekonomi.png": "c11_ekonomi_en.png", "v2_scenarios.png": "v2_scenarios_en.png", "/d2.png": "/d2_en.png"}
def tr(o, key=None):
    if isinstance(o, dict): return {k: (v if k in ("names", "clip", "type", "dir") else tr(v, k)) for k, v in o.items()}
    if isinstance(o, list): return [tr(x, key) for x in o]
    if isinstance(o, str):
        if key == "src":
            for a, b in EN_FIG.items(): o = o.replace(a, b)
            return o
        return EN.get(o, o)
    return o
for k in list(V):
    e = tr(copy.deepcopy(V[k])); e.update(lang="en", locale="en-US", light=1, footage="footage_light"); V[k + "_en"] = e
HEAD_EN = HEAD.replace('<html lang="id">', '<html lang="en" data-theme="light">')
for k, v in V.items():
    open(f"{k}.html", "w", encoding="utf-8").write((HEAD_EN if k.endswith("_en") else HEAD).format(t=k, cls="v" if k.startswith("ad") else "", cfg=json.dumps(v, ensure_ascii=False)))
    print(k, round(sum(s["dur"] for s in v["scenes"]) - .5 * (len(v["scenes"]) - 1), 1), "s")
json.dump({k: [round(sum(s["dur"] - .5 for s in v["scenes"][:i]), 2) for i in range(len(v["scenes"]))] for k, v in V.items()}, open("scene_marks.json", "w"))
