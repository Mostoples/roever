"""Bangun paper ROEVER versi refined (.docx) = teks asli verbatim (paper_struct.json) + visual baru.
python paper/build_paper.py            -> paper/ROEVER_Full_Paper_Refined.docx
python paper/build_paper.py --review   -> paper/ROEVER_Full_Paper_Refined_REVIEW.docx (teks tambahan di-highlight)
"""
import json, os, re, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda *p: os.path.join(R, *p)
REVIEW = "--review" in sys.argv
items = json.load(open(F("paper", "paper_struct.json"), encoding="utf-8"))

# ---------------- sisipan: indeks paragraf asli -> daftar blok baru ----------------
# blok: ("p", teks) paragraf baru | ("fig", key, path, caption, width_cm) | ("h2", judul)
# {key} di teks diganti nomor gambar otomatis.
S = {"paper": "Sumber: data hasil uji pada penelitian ini.", "sim": "Sumber: simulasi digital twin ROEVER yang dikalibrasi ke titik uji.",
     "ilu": "Ilustrasi format lembar kalibrasi; nilai titik pada grafik adalah contoh dan perlu diganti dengan data kalibrasi ROEVER-01.",
     "ext": "Sumber: diolah dari [1] dan [3].", "own": "Sumber: dokumentasi rancangan tim (render 3D Blender)."}
INS = {
    4: [("p", "Komposisi kapasitas tersebut divisualisasikan pada {c01}, yang memperlihatkan dominasi PLTU batubara dibandingkan energi terbarukan."),
        ("fig", "c01", "figures/out/c01_bauran_pembangkit.png", "Bauran kapasitas pembangkit listrik nasional April 2026. " + S["ext"], 14)],
    5: [("p", "Kesenjangan antara potensi dan pemanfaatan energi air tersebut ditunjukkan pada {c02}."),
        ("fig", "c02", "figures/out/c02_potensi_air.png", "Potensi dan pemanfaatan energi air di Indonesia. " + S["ext"], 14)],
    6: [("p", "Situasi masalah tersebut beserta pemangku kepentingan, aliran energi, data, dan biaya, serta kekhawatiran yang muncul di lapangan dirangkum dalam rich picture pada {d1}."),
        ("fig", "d1", "figures/out/d1.png", "Rich picture situasi masalah elektrifikasi desa dan peran ROEVER. Sumber: analisis tim; ilustrasi desa dari render 3D.", 16)],
    17: [("p", "Mengacu pada empat lapisan tersebut, arsitektur AIoT yang diterapkan pada ROEVER ditunjukkan pada {d2}. Pada arsitektur ini, keputusan proteksi diambil di lapisan pemrosesan sehingga tetap berjalan meskipun tautan ke internet terputus."),
         ("fig", "d2", "figures/out/d2.png", "Arsitektur sistem AIoT ROEVER empat lapisan. Sumber: rancangan tim.", 16)],
    41: [("p", "Rincian komponen modul beserta asal materialnya ditunjukkan pada tampilan terurai {d6}, sedangkan konfigurasi paralel tiga modul untuk menambah kapasitas ditunjukkan pada {r_array}."),
         ("fig", "d6", "figures/out/d6.png", "Tampilan terurai komponen modul ROEVER. " + S["own"], 12.5),
         ("fig", "r_array", "web/assets/img/roever_array.webp", "Konfigurasi modular tiga unit ROEVER yang dipasang paralel pada satu pipa header. " + S["own"], 15)],
    44: [("p", "Alur algoritma deteksi anomali dan proteksi yang dijalankan firmware ESP32 setiap detik, termasuk jeda tunggu start-up dan mekanisme store-and-forward, ditunjukkan pada {d3}."),
         ("fig", "d3", "figures/out/d3.png", "Diagram alir algoritma deteksi anomali dan proteksi pada ESP32. Sumber: rancangan tim.", 11.5)],
    49: [("p", "Kalibrasi dilakukan dengan membandingkan pembacaan sensor terhadap alat ukur acuan pada beberapa titik, lalu persamaan koreksi linear dan koefisien determinasi dicatat. Format lembar kalibrasi yang digunakan ditunjukkan pada {c13}."),
         ("fig", "c13", "figures/out/c13_kalibrasi_sensor.png", "Kalibrasi titik ganda sensor debit, tegangan, dan suhu. " + S["ilu"], 16)],
    55: [("h2", "3.7. Pemodelan dan Simulasi Digital Twin"),
         ("p", "Untuk melengkapi pengujian laboratorium, dikembangkan model digital twin numerik yang merangkai lima submodel, yaitu hidraulik, turbin dan generator, kelistrikan, termal-mekanis, serta gangguan dan Edge AI ({d4}). Efisiensi keseluruhan dimodelkan sebagai fungsi Gaussian asimetris terhadap debit dan head yang mencapai puncak 52,3% pada titik desain H = 5,0 m dan Q = 8 L/s, sehingga model menghasilkan 205 W pada titik uji. Model termal dikalibrasi agar suhu tunak beban penuh sama dengan 57 °C hasil uji."),
         ("fig", "d4", "figures/out/d4.png", "Rantai pemodelan digital twin ROEVER. Sumber: rancangan tim.", 16),
         ("p", "Peta kinerja hasil model pada rentang rig uji ditunjukkan pada {c03}. Peta ini digunakan untuk memperkirakan daya pada kombinasi head dan debit yang belum diuji secara langsung, dan perlu divalidasi dengan pengukuran variasi Q–H pada tahap berikutnya."),
         ("fig", "c03", "figures/out/c03_peta_kinerja.png", "Peta kinerja daya listrik dan kontur efisiensi modul ROEVER terhadap debit dan head. " + S["sim"], 14),
         ("h2", "3.8. Rancangan Perangkat Lunak Dasbor"),
         ("p", "Dasbor dibangun sebagai aplikasi web (HTML, CSS, dan JavaScript) dengan kontrol akses berbasis peran. Admin mengelola pengguna dan ambang proteksi, operator memantau modul dan menangani peringatan, sedangkan warga mendapat tampilan yang disederhanakan sesuai temuan evaluasi TAM. Use case aplikasi ditunjukkan pada {d5}."),
         ("fig", "d5", "figures/out/d5.png", "Diagram use case aplikasi web ROEVER. Sumber: rancangan tim.", 14)],
    59: [("p", "Hubungan daya dan efisiensi terhadap debit pada head 5,0 m ditunjukkan pada {c04}, sedangkan sebaran tegangan dan frekuensi pada empat tingkat beban serta kenaikan suhu generator pada beban penuh ditunjukkan pada {c05} dan {c06}. Titik uji 205 W dan batas 209–231 V, 49–51 Hz, serta 57 °C merupakan hasil pengukuran, sedangkan kurva di antaranya berasal dari model digital twin."),
         ("fig", "c04", "figures/out/c04_kurva_daya_efisiensi.png", "Daya listrik dan efisiensi terhadap debit pada H = 5,0 m. Titik kuning: hasil uji; kurva: simulasi digital twin.", 13.5),
         ("fig", "c05", "figures/out/c05_kestabilan_vf.png", "Tegangan dan frekuensi keluaran pada beban 25–100% terhadap pita aman. " + S["sim"], 14),
         ("fig", "c06", "figures/out/c06_suhu_generator.png", "Kenaikan suhu generator pada beban penuh. Garis 57 °C: hasil uji; kurva: simulasi model termal orde satu.", 13.5)],
    61: [("p", "Matriks konfusi hasil uji injeksi gangguan ditunjukkan pada {c07}, sedangkan contoh respons model terhadap sumbatan sampah, yaitu lonjakan getaran yang diikuti kenaikan probabilitas kelas beban lebih mekanis, ditunjukkan pada {c08}."),
         ("fig", "c07", "figures/out/c07_confusion_matrix.png", "Matriks konfusi deteksi Edge AI pada 40 siklus gangguan dan 40 siklus normal. " + S["paper"], 9),
         ("fig", "c08", "figures/out/c08_deteksi_gangguan.png", "Contoh respons Edge AI terhadap sumbatan sampah pada jendela 10 detik. " + S["sim"], 13.5)],
    62: [("p", "Anggaran tautan LoRa pada 922 MHz dibandingkan dengan sensitivitas penerima SX1276 ditunjukkan pada {c09}. Margin yang besar hingga 3 km konsisten dengan rasio pengiriman paket 98,2% yang terukur."),
         ("fig", "c09", "figures/out/c09_lora_link_budget.png", "Estimasi RSSI tautan LoRa terhadap jarak. Kurva: model log-distance; rentang hijau dan nilai PDR: hasil uji.", 13.5),
         ("p", "Tampilan sistem yang dihasilkan ditunjukkan pada {d7}. Antarmuka terdiri atas landing page, login berbasis peran, serta dasbor dengan ringkasan peta energi desa, digital twin 3D dengan injeksi gangguan, panel Edge AI, topologi LoRa, perawatan prediktif, perencana lokasi, dan Mode Warga yang disederhanakan."),
         ("fig", "d7", "figures/out/d7.png", "Tampilan sistem web ROEVER. Data pada dasbor berasal dari mode simulasi digital twin.", 16)],
    64: [("p", "Skalabilitas kapasitas terhadap jumlah modul paralel ditunjukkan pada {c12}."),
         ("fig", "c12", "figures/out/c12_skalabilitas.png", "Daya total dan energi harian terhadap jumlah modul paralel, dihitung dari titik uji 205 W dan 4,9 kWh/hari per modul.", 13.5)],
    65: [("p", "Perbandingan biaya modul dan sensitivitas biaya energi terhadap faktor kapasitas ditunjukkan pada {c11}, sedangkan skor TAM per dimensi ditunjukkan pada {c10}."),
         ("fig", "c11", "figures/out/c11_ekonomi.png", "Biaya komponen per modul dan sensitivitas biaya energi (LCOE) terhadap faktor kapasitas. Biaya material baru diestimasi dari penghematan 35%.", 15),
         ("fig", "c10", "figures/out/c10_tam.png", "Skor penerimaan pengguna berdasarkan TAM. " + S["paper"], 13.5)],
    66: [("p", "Sebagai gambaran penerapan, {c14} menunjukkan contoh perencanaan lokasi dengan debit musiman untuk 20 rumah tangga, yang memperlihatkan potensi defisit pada puncak kemarau. Skenario penerapan tiga modul di tepi sungai ditunjukkan pada {r_village}."),
         ("fig", "c14", "figures/out/c14_perencanaan_musiman.png", "Contoh perencanaan pasokan dan kebutuhan energi per bulan. " + S["sim"], 13.5),
         ("fig", "r_village", "web/assets/img/village_dusk.webp", "Ilustrasi skenario penerapan tiga modul ROEVER yang memasok listrik rumah dan lampu jalan desa. Sumber: render 3D tim dengan aset pendukung Sketchfab (CC-BY).", 16)],
}
ORIG_FIG = {30: "paper/orig_fig_p7.png", 41: "paper/orig_fig_p8.png"}

# ---------------- penomoran gambar (dua lintasan) ----------------
num, figlist, chap, cnt = {}, [], 0, 0
for i, it in enumerate(items):
    if it["type"] == "h1":
        m = re.search(r"CHAPTER (\d)", it["text"]); chap = int(m.group(1)) if m else chap; cnt = 0
    if it["type"] == "caption": cnt += 1; figlist.append((f"{chap}.{cnt}", re.sub(r"^Gambar \d+\.\d+\.\s*", "", it["text"])))
    for blk in INS.get(i, []):
        if blk[0] == "fig": cnt += 1; num[blk[1]] = f"{chap}.{cnt}"; figlist.append((num[blk[1]], blk[3]))
ref = lambda t: re.sub(r"\{(\w+)\}", lambda m: f"Gambar {num[m.group(1)]}", t)

# ---------------- dokumen ----------------
doc = Document()
sec = doc.sections[0]; sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(3); sec.top_margin = sec.bottom_margin = Cm(2.5)
st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
pf = st.paragraph_format; pf.line_spacing = 1.15; pf.space_after = Pt(6)
for name, size in (("Heading 1", 13), ("Heading 2", 11.5)):
    h = doc.styles[name]; h.font.name = "Arial"; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0)
    h.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = h.element.rPr.rFonts; [rf.set(qn(a), "Arial") for a in ("w:ascii", "w:hAnsi", "w:cs")]
    h.paragraph_format.space_before = Pt(12 if size > 12 else 8); h.paragraph_format.space_after = Pt(6); h.paragraph_format.keep_with_next = True
cap = doc.styles.add_style("Caption ROEVER", 1); cap.base_style = doc.styles["Normal"]; cap.font.size = Pt(9.5)
cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER; cap.paragraph_format.space_after = Pt(10)

def field(par, code):
    r = par.add_run(); b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); r._r.append(b)
    r = par.add_run(); t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = code; r._r.append(t)
    r = par.add_run(); s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate"); r._r.append(s)
    par.add_run("Klik kanan → Update Field untuk memperbarui.")
    r = par.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r._r.append(e)

def para(text, new=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, italic_terms=True):
    p = doc.add_paragraph(); p.alignment = align
    for k, part in enumerate(re.split(r"\b(Edge AI|TinyML|run-of-river|predictive maintenance|store-and-forward|rich picture|digital twin|head|runner|gateway|under-voltage|commissioning|landing page)\b", text)):
        if not part: continue
        r = p.add_run(part); r.italic = k % 2 == 1 and italic_terms
        if new and REVIEW: r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p

def figure(path, caption, width, key=None, new=True):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
    src = F(path)
    if src.endswith(".webp"):
        from PIL import Image
        png = F("paper", "_" + os.path.basename(src).replace(".webp", ".png")); Image.open(src).convert("RGB").save(png); src = png
    p.add_run().add_picture(src, width=Cm(width))
    c = doc.add_paragraph(style="Caption ROEVER")
    r = c.add_run(f"Gambar {num[key]}. " if key else ""); r.bold = True
    r2 = c.add_run(caption)
    if new and REVIEW: r.font.highlight_color = r2.font.highlight_color = WD_COLOR_INDEX.YELLOW

# --- sampul ---
title = "ROEVER: LOW-COST MODULAR AND SCALABLE MICRO-HYDROPOWER FROM RECYCLED MATERIALS WITH AIOT PREDICTIVE MAINTENANCE FOR AFFORDABLE ENERGY 5.0 IN RURAL COMMUNITIES"
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run(title); r.bold = True; r.font.size = Pt(14)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(30); p.add_run().add_picture(F("paper", "orig_logo.png"), width=Cm(5))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(30); r = p.add_run("COMPILED BY:"); r.bold = True
for n in ["Ananda Akhtar Aryansyah Khasani", "Maheswara Nala Wisadewa", "Azra Daniswara Tyandaru", "Muhammad Rifat Abdullah", "Arham Zulfagar Probohudono", "Farand Aricalvaro Yunus"]:
    p = doc.add_paragraph(n); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(40); r = p.add_run("SMA NEGERI 1 SURAKARTA\n2026"); r.bold = True; r.font.size = Pt(13)
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
# --- daftar isi & daftar gambar ---
doc.add_paragraph("DAFTAR ISI", style="Heading 1").alignment = WD_ALIGN_PARAGRAPH.CENTER
field(doc.add_paragraph(), r'TOC \o "1-2" \h \z \u')
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
doc.add_paragraph("DAFTAR GAMBAR", style="Heading 1").alignment = WD_ALIGN_PARAGRAPH.CENTER
for n, c in figlist:
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3); p.paragraph_format.left_indent = Cm(2.2); p.paragraph_format.first_line_indent = Cm(-2.2)
    p.add_run(f"Gambar {n}.\t").bold = True; p.add_run(c.split(". Sumber")[0].split(". Ilustrasi format")[0].split(". Titik kuning")[0].split(". Garis 57")[0].split(". Kurva:")[0].rstrip("."))
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# --- isi ---
first_h1 = True
for i, it in enumerate(items):
    t, x = it["type"], it["text"]
    if t == "h1":
        if not first_h1: doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        first_h1 = False
        m = re.match(r"(CHAPTER \d) (.+)", x)
        h = doc.add_paragraph(style="Heading 1"); h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        h.add_run(m.group(1) + "\n" + m.group(2) if m else x)
    elif t == "h2": doc.add_paragraph(x, style="Heading 2")
    elif t == "p": para(x).paragraph_format.first_line_indent = Cm(0) if x.endswith(":") else Cm(0)
    elif t == "li":
        p = para(x); p.paragraph_format.left_indent = Cm(0.63); p.paragraph_format.first_line_indent = Cm(-0.63)
    elif t == "kw":
        p = doc.add_paragraph(); r = p.add_run("Keywords: "); r.bold = True; p.add_run(x.split(":", 1)[1].strip()).italic = True
    elif t == "caption":
        figure(ORIG_FIG[i], re.sub(r"^Gambar \d+\.\d+\.\s*", "", x), 14, None, new=False)
        doc.paragraphs[-1].runs[0].text = x.split(". ", 1)[0] + ". " if False else ""
        c = doc.paragraphs[-1]; c.runs[0].text = ""; c.runs[1].text = ""; r = c.add_run(x[:12]); r.bold = True; c.add_run(x[12:])
    elif t == "ref":
        p = doc.add_paragraph(x); p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9); p.paragraph_format.space_after = Pt(4)
        for r in p.runs: r.font.size = Pt(10)
    for blk in INS.get(i, []):
        if blk[0] == "p": para(ref(blk[1]), new=True)
        elif blk[0] == "h2":
            h = doc.add_paragraph(blk[1], style="Heading 2")
            if REVIEW: [setattr(r.font, "highlight_color", WD_COLOR_INDEX.YELLOW) for r in h.runs]
        elif blk[0] == "fig": figure(blk[2], blk[3], blk[4], blk[1])
# referensi aset 3D
if True:
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9)
    r = p.add_run("[19] Sketchfab contributors (lemedesign, ar.jethin, takamaru, Cyrus_JS, sunboxgames, shashkinv1ad, wojteX), aset 3D pendukung ilustrasi, lisensi CC BY 4.0. [Online]. Available: https://sketchfab.com")
    r.font.size = Pt(10)
    if REVIEW: r.font.highlight_color = WD_COLOR_INDEX.YELLOW

# nomor halaman di footer
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; field(fp, "PAGE")
out = F("paper", "ROEVER_Full_Paper_Refined" + ("_REVIEW" if REVIEW else "") + ".docx")
doc.save(out); print("saved", out, "| figures:", len(figlist))
