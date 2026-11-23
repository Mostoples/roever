"""Deck ROEVER (python-pptx) 16:9, tema gelap selaras web. python deck/build_deck.py -> deck/ROEVER_Presentasi.pptx"""
import os, copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image, ImageDraw, ImageFilter

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = lambda *p: os.path.join(R, *p)
ABYSS, DEEP, PANEL = RGBColor(0x03, 0x08, 0x10), RGBColor(0x06, 0x11, 0x1F), RGBColor(0x0B, 0x1B, 0x2E)
INK, INK2, MUT = RGBColor(0xEA, 0xF6, 0xFF), RGBColor(0xA9, 0xC3, 0xD9), RGBColor(0x6C, 0x88, 0xA3)
WATER, VOLT, OK, BAD = RGBColor(0x22, 0xD3, 0xEE), RGBColor(0xFA, 0xCC, 0x15), RGBColor(0x34, 0xD3, 0x99), RGBColor(0xF4, 0x3F, 0x5E)
HEAD, BODY, MONO = "Bahnschrift SemiBold", "Segoe UI", "Consolas"

# aura orb
os.makedirs(F("deck", "_a"), exist_ok=True)
def orb(path, rgb, a=170):
    im = Image.new("RGBA", (800, 800), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((150, 150, 650, 650), fill=rgb + (a,))
    im.filter(ImageFilter.GaussianBlur(120)).save(path)
orb(F("deck", "_a", "orb_w.png"), (34, 211, 238), 120); orb(F("deck", "_a", "orb_v.png"), (250, 204, 21), 70)
def png(src):
    if src.endswith(".webp"):
        out = F("deck", "_a", os.path.basename(src).replace(".webp", ".png"))
        if not os.path.exists(out): Image.open(src).save(out)
        return out
    return src

prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BL = prs.slide_layouts[6]

def morph(slide):
    xml = ('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
           '<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
           '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow"><p159:morph option="byObject"/></p:transition></mc:Choice>'
           '<mc:Fallback><p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')
    el = etree.fromstring(xml); sld = slide._element
    anchor = sld.find(qn("p:clrMapOvr")); (anchor.addnext(el) if anchor is not None else sld.insert(2, el))

def new(num=None, chap=None):
    s = prs.slides.add_slide(BL)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = ABYSS
    s.shapes.add_picture(F("deck", "_a", "orb_w.png"), Inches(8.3), Inches(-2.6), Inches(7.5), Inches(7.5)).name = "AURA1"
    s.shapes.add_picture(F("deck", "_a", "orb_w.png"), Inches(-3.5), Inches(4), Inches(6.5), Inches(6.5)).name = "AURA2"
    if num:
        t = text(s, f"{num:02d}", Inches(12.35), Inches(7.0), Inches(.8), Inches(.35), 10, MUT, MONO, align=PP_ALIGN.RIGHT)
        s.shapes.add_picture(F("web", "assets", "img", "logo.svg").replace(".svg", ".svg"), 0, 0, 1, 1)._element.getparent().remove(s.shapes[-1]._element) if False else None
        text(s, "ROEVER", Inches(.6), Inches(7.0), Inches(2), Inches(.35), 10, MUT, HEAD)
    morph(s); return s

def text(s, t, x, y, w, h, size, color=INK, font=BODY, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name=None, spacing=1.1):
    tb = s.shapes.add_textbox(x, y, w, h); tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(t.split("\n") if isinstance(t, str) else t):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = align; p.line_spacing = spacing
        runs = line if isinstance(line, list) else [(line, color)]
        for seg, col in runs:
            r = p.add_run(); r.text = seg; r.font.size = Pt(size); r.font.color.rgb = col; r.font.name = font; r.font.bold = bold
    if name: tb.name = name
    return tb

def header(s, chip, l1, l2, desc=None, y=Inches(.38)):
    c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(.6), y, Inches(len(chip) * .105 + .5), Inches(.34)); c.name = "CHIP"
    c.adjustments[0] = .5; c.fill.solid(); c.fill.fore_color.rgb = RGBColor(0x0A, 0x22, 0x33); c.line.color.rgb = RGBColor(0x1B, 0x6E, 0x86); c.line.width = Pt(1)
    tf = c.text_frame; tf.margin_top = tf.margin_bottom = 0; p = tf.paragraphs[0]; r = p.add_run(); r.text = chip.upper(); r.font.size = Pt(10); r.font.name = MONO; r.font.bold = True; r.font.color.rgb = WATER
    text(s, [[(l1 + " ", INK), (l2, WATER)]], Inches(.6), y + Inches(.44), Inches(12), Inches(.7), 32, font=HEAD, name="TITLE")
    if desc: text(s, desc, Inches(.6), y + Inches(1.15), Inches(11.8), Inches(.6), 15, INK2, name="DESC")

def card(s, x, y, w, h, fill=PANEL, line=RGBColor(0x1A, 0x34, 0x4D), name=None):
    c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h); c.adjustments[0] = .06
    c.fill.solid(); c.fill.fore_color.rgb = fill; c.line.color.rgb = line; c.line.width = Pt(1); c.shadow.inherit = False
    if name: c.name = name
    return c

def pic(s, src, x, y, w=None, h=None, white=False, name=None, pad=Inches(.12)):
    src = png(src)
    iw, ih = Image.open(src).size
    if w and h:   # muat di dalam kotak, pertahankan rasio
        k = min(w / iw, h / ih); ww, hh = int(iw * k), int(ih * k); x, y = x + (w - ww) // 2, y + (h - hh) // 2; w, h = ww, hh
    elif w: h = int(w * ih / iw)
    else: w = int(h * iw / ih)
    if white: card(s, x - pad, y - pad, w + 2 * pad, h + 2 * pad, RGBColor(255, 255, 255), RGBColor(255, 255, 255))
    p = s.shapes.add_picture(src, x, y, w, h)
    if name: p.name = name
    return p

def stat(s, x, y, v, l, w=Inches(2.85), color=INK, name=None):
    card(s, x, y, w, Inches(1.25), name=name)
    text(s, v, x + Inches(.22), y + Inches(.15), w - Inches(.3), Inches(.6), 28, color, MONO, True)
    text(s, l, x + Inches(.22), y + Inches(.78), w - Inches(.3), Inches(.4), 12, INK2)

def bullets(s, items, x, y, w, size=15, gap=.62):
    for i, (b, d) in enumerate(items):
        dot = s.shapes.add_shape(MSO_SHAPE.OVAL, x, y + Inches(i * gap + .1), Inches(.14), Inches(.14)); dot.fill.solid(); dot.fill.fore_color.rgb = WATER; dot.line.fill.background()
        text(s, [[(b + " ", INK), (d, INK2)]], x + Inches(.3), y + Inches(i * gap), w, Inches(gap), size)

IMG = lambda *p: F("web", "assets", "img", *p); FIG = lambda n: F("figures", "out", n + ".png"); SHOT = lambda n: F("figures", "shots", n + ".png")
W, H = prs.slide_width, prs.slide_height

# 1 sampul
s = new()
pic(s, IMG("roever_hero.webp"), Inches(7.2), Inches(.4), h=Inches(6.7), name="HERO")
text(s, "PLTMH · EDGE AI · LORA", Inches(.7), Inches(1.2), Inches(6), Inches(.4), 12, WATER, MONO, True)
text(s, [[("Arus sungai", INK)], [("jadi listrik.", INK)], [("Dijaga oleh AI.", WATER)]], Inches(.7), Inches(1.75), Inches(7), Inches(2.6), 50, font=HEAD, name="TITLE", spacing=.95)
text(s, "ROEVER: low-cost modular and scalable micro-hydropower from recycled materials with AIoT predictive maintenance for Affordable Energy 5.0 in rural communities.", Inches(.7), Inches(4.45), Inches(6.4), Inches(1), 14, INK2)
text(s, "Ananda Akhtar Aryansyah Khasani · Maheswara Nala Wisadewa · Azra Daniswara Tyandaru · Muhammad Rifat Abdullah · Arham Zulfagar Probohudono · Farand Aricalvaro Yunus", Inches(.7), Inches(5.6), Inches(6.4), Inches(.8), 11, MUT)
text(s, "SMA NEGERI 1 SURAKARTA · 2026", Inches(.7), Inches(6.45), Inches(6), Inches(.4), 12, VOLT, MONO, True)

# 2 masalah
s = new(2); header(s, "01 · Masalah", "Air melimpah,", "listrik desa tertinggal.", "Kapasitas nasional didominasi fosil, potensi air belum tergarap, dan PLTMH desa dirawat manual.")
stat(s, Inches(.6), Inches(2.6), "85%", "kapasitas pembangkit dari fosil (91,58 / 108 GW)", Inches(3.6), VOLT)
stat(s, Inches(.6), Inches(4.05), "±6,4%", "potensi energi air yang sudah dimanfaatkan", Inches(3.6), WATER)
stat(s, Inches(.6), Inches(5.5), "Manual", "pemantauan PLTMH: reaktif & bergantung internet", Inches(3.6), BAD)
pic(s, FIG("c01_bauran_pembangkit"), Inches(4.75), Inches(2.55), Inches(8), Inches(2.2), white=True)
pic(s, FIG("c02_potensi_air"), Inches(4.75), Inches(5.1), Inches(4.7), Inches(1.9), white=True)
text(s, "Sumber: [1] Bisnis.com (2026), [3] Taufiqurrahman & Windarta (2020).", Inches(9.8), Inches(5.9), Inches(3.2), Inches(.6), 10, MUT)

# 3 rich picture
s = new(3); header(s, "02 · Situasi masalah", "Rich picture", "pemangku kepentingan.", None)
pic(s, FIG("d1"), Inches(.6), Inches(1.55), Inches(12.1), Inches(5.3), white=True)

# 4 solusi
s = new(4); header(s, "03 · Solusi", "Modular, vertikal,", "dari material daur ulang.", "ROEVER menggabungkan tiga aspek dalam satu sistem.")
pic(s, IMG("recycle_story.webp"), Inches(.4), Inches(2.4), Inches(6.6), Inches(4.4))
bullets(s, [("Turbin Francis vertikal", "tapak ringkas, dikopel langsung ke generator AC magnet permanen."),
            ("±60% massa daur ulang", "drum baja bekas, PVC sisa, besi siku bekas: hemat biaya ±35%."),
            ("Modular & paralel", "kapasitas mengikuti debit; satu modul dilepas ±18 menit tanpa mematikan yang lain."),
            ("Edge AI + LoRa", "perawatan prediktif tetap bekerja meski lokasi tanpa internet.")], Inches(7.2), Inches(2.6), Inches(5.6), 15, .95)

# 5 desain
s = new(5); header(s, "04 · Desain prototipe", "ROEVER-01:", "komponen modul.", None)
pic(s, FIG("d6"), Inches(.6), Inches(1.5), Inches(6.3), Inches(5.4), white=True)
pic(s, IMG("roever_array.webp"), Inches(7.1), Inches(1.6), Inches(5.8), Inches(3.4), name="ARRAY")
text(s, "Konfigurasi 3 modul paralel pada satu pipa header", Inches(7.3), Inches(4.95), Inches(5.6), Inches(.4), 12, INK2, align=PP_ALIGN.CENTER)
stat(s, Inches(7.3), Inches(5.5), "16 + 13", "sudu pengarah + sudu runner", Inches(2.7))
stat(s, Inches(10.15), Inches(5.5), "220 V", "generator PMG, 50 Hz", Inches(2.7), VOLT)

# 6 arsitektur
s = new(6); header(s, "05 · Sistem AIoT", "Empat lapisan,", "keputusan di lokasi.", "Sensor → ESP32 Edge AI → LoRa → gateway & dasbor.")
pic(s, FIG("d2"), Inches(.6), Inches(2.45), Inches(12.1), Inches(4.4), white=True)

# 7 algoritma
s = new(7); header(s, "06 · Algoritma", "Edge AI", "& proteksi.", None)
pic(s, FIG("d3"), Inches(.6), Inches(1.45), Inches(4.4), Inches(5.6), white=True)
bullets(s, [("Fitur jendela 10 s:", "rata-rata, simpangan baku, nilai puncak dari 6 sensor."),
            ("Jaringan saraf kecil (TinyML):", "dikuantisasi di ESP32, inferensi 12 ms."),
            ("4 kelas:", "normal · beban lebih mekanis (sumbatan) · under-voltage · lonjakan arus."),
            ("Relai proteksi:", "memutus beban pada gangguan berat."),
            ("Jeda tunggu start-up:", "mengurangi alarm palsu saat katup dibuka."),
            ("Store-and-forward:", "data disimpan saat LoRa putus, dikirim ulang saat pulih.")], Inches(5.5), Inches(1.7), Inches(7.2), 15, .85)

# 8 pemodelan
s = new(8); header(s, "07 · Pemodelan", "Digital twin", "terkalibrasi.", "Model dipakai untuk perencanaan lokasi dan mode simulasi dasbor; titik uji 205 W / η 52,3%.")
pic(s, FIG("d4"), Inches(.6), Inches(2.45), Inches(6.6), Inches(4.4), white=True)
pic(s, FIG("c03_peta_kinerja"), Inches(7.55), Inches(2.45), Inches(5.2), Inches(4.4), white=True)

# 9 hasil hardware
s = new(9); header(s, "08 · Hasil perangkat keras", "205 W,", "η 52,3%, tegangan stabil.", None)
for i, (v, l, c) in enumerate([("205 W", "daya maks @ H 5 m, Q 8 L/s", VOLT), ("52,3%", "efisiensi (392 W hidraulik)", WATER), ("209–231 V", "±5% dari 220 V; 49–51 Hz", INK), ("57 °C", "suhu generator maks", INK)]):
    stat(s, Inches(.6 + i * 3.08), Inches(1.5), v, l, Inches(2.9), c)
pic(s, FIG("c04_kurva_daya_efisiensi"), Inches(.6), Inches(3.05), Inches(6.1), Inches(3.8), white=True)
pic(s, FIG("c05_kestabilan_vf"), Inches(7.0), Inches(3.05), Inches(5.75), Inches(3.8), white=True)

# 10 hasil software
s = new(10); header(s, "09 · Hasil perangkat lunak", "95,0% akurat,", "98,2% paket sampai.", None)
for i, (v, l, c) in enumerate([("95,0%", "akurasi (38/40 + 38/40)", WATER), ("12 ms", "inferensi per jendela", INK), ("98,2%", "PDR LoRa hingga 3 km", VOLT), ("1,4 s", "latensi modul → dasbor", INK)]):
    stat(s, Inches(.6 + i * 3.08), Inches(1.5), v, l, Inches(2.9), c)
pic(s, FIG("c07_confusion_matrix"), Inches(.6), Inches(3.05), Inches(3.4), Inches(3.8), white=True)
pic(s, FIG("c08_deteksi_gangguan"), Inches(4.35), Inches(3.05), Inches(4.2), Inches(3.8), white=True)
pic(s, FIG("c09_lora_link_budget"), Inches(8.9), Inches(3.05), Inches(3.85), Inches(3.8), white=True)

# 11 tampilan sistem
s = new(11); header(s, "10 · Tampilan sistem", "Web app:", "landing, login, dasbor.", "HTML · CSS · JS native, digital twin 3D (three.js), efek air & listrik, kontrol akses berbasis peran.")
for i, n in enumerate(["01_landing_hero", "11_app_overview", "12_app_module", "20_app_ai", "21_app_lora", "30_app_warga"]):
    x, y = Inches(.6 + (i % 3) * 4.1), Inches(2.45 + (i // 3) * 2.3)
    p = pic(s, SHOT(n), x, y, w=Inches(3.9)); p.line.color.rgb = RGBColor(0x1B, 0x3A, 0x55)

# 12 use case
s = new(12); header(s, "11 · Use case", "Tiga modul,", "satu desa menyala.", None)
pic(s, IMG("village_dusk.webp"), Inches(.6), Inches(1.5), w=Inches(7.6), name="VILLAGE")
pic(s, FIG("c14_perencanaan_musiman"), Inches(8.55), Inches(1.6), Inches(4.2), Inches(2.6), white=True)
bullets(s, [("4,9 kWh/hari", "per modul ≈ 20 lampu LED 10 W × 12 jam."), ("Perencana lokasi", "memperhitungkan debit musiman."), ("Mode Warga", "status sederhana: aman / sedang ditangani.")], Inches(8.5), Inches(4.6), Inches(4.3), 13, .72)
text(s, "Skenario ilustratif (render 3D, aset pendukung Sketchfab CC-BY).", Inches(.6), Inches(5.95), Inches(7.6), Inches(.4), 10, MUT)

# 13 ekonomi
s = new(13); header(s, "12 · Ekonomi & penerimaan", "Rp800/kWh,", "skor TAM 84,6%.", None)
for i, (v, l, c) in enumerate([("Rp6,5 jt", "komponen per modul", INK), ("−35%", "vs material baru", OK), ("Rp800", "per kWh (10 th, CF 80%)", VOLT), ("84,6%", "TAM: kegunaan 88,0%, kemudahan 80,4%", WATER)]):
    stat(s, Inches(.6 + i * 3.08), Inches(1.5), v, l, Inches(2.9), c)
pic(s, FIG("c11_ekonomi"), Inches(.6), Inches(3.05), Inches(6.3), Inches(3.8), white=True)
pic(s, FIG("c12_skalabilitas"), Inches(7.2), Inches(3.05), Inches(5.55), Inches(3.8), white=True)

# 14 kesimpulan & peta jalan
s = new(14); header(s, "13 · Kesimpulan", "Layak untuk", "elektrifikasi desa.", None)
bullets(s, [("Kinerja:", "205 W @ 5 m, 8 L/s; η 52,3%; tegangan ±5% dari 220 V."), ("AIoT:", "Edge AI 95,0% di lokasi; LoRa 98,2% hingga 3 km."),
            ("Kelayakan:", "modular tanpa henti total, Rp800/kWh, TAM 84,6%.")], Inches(.6), Inches(1.65), Inches(6), 15, .95)
steps = [("Uji lapangan", "sungai & irigasi, debit musiman"), ("Uji ketahanan", "material daur ulang & runner"), ("Pengendali beban", "ELC untuk menjaga frekuensi"), ("Dasbor warga", "penyederhanaan tampilan")]
for i, (a, b) in enumerate(steps):
    y = Inches(1.6 + i * 1.3); card(s, Inches(7.2), y, Inches(5.5), Inches(1.1))
    text(s, f"{i + 1:02d}", Inches(7.45), y + Inches(.3), Inches(.8), Inches(.5), 20, VOLT, MONO, True)
    text(s, a, Inches(8.3), y + Inches(.17), Inches(4.3), Inches(.45), 17, INK, HEAD); text(s, b, Inches(8.3), y + Inches(.6), Inches(4.3), Inches(.4), 12, INK2)
text(s, "PENGEMBANGAN SELANJUTNYA", Inches(7.2), Inches(1.15), Inches(5), Inches(.4), 11, WATER, MONO, True)

# 15 penutup
s = new()
pic(s, IMG("roever_hero.webp"), Inches(4.67), Inches(.5), h=Inches(4.3), name="HERO")
text(s, [[("Arus sungai jadi listrik. ", INK), ("Dijaga oleh AI.", WATER)]], Inches(.6), Inches(4.9), Inches(12.1), Inches(.9), 36, font=HEAD, align=PP_ALIGN.CENTER, name="TITLE")
text(s, "Terima kasih · Tim ROEVER · SMA Negeri 1 Surakarta · 2026", Inches(.6), Inches(5.9), Inches(12.1), Inches(.5), 15, INK2, align=PP_ALIGN.CENTER)
text(s, "Demo: web/index.html · Video: video/*.mp4", Inches(.6), Inches(6.45), Inches(12.1), Inches(.4), 11, MUT, MONO, align=PP_ALIGN.CENTER)

out = F("deck", "ROEVER_Presentasi.pptx"); prs.save(out); print("saved", out, len(prs.slides), "slides")
