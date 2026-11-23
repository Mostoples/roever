"""Word COM: update semua field (TOC, PAGE) lalu simpan PDF. python tools/docx2pdf.py a.docx [b.docx ...]"""
import sys, os, win32com.client as w
app = w.DispatchEx("Word.Application"); app.Visible = False; app.DisplayAlerts = 0
try:
    for f in sys.argv[1:]:
        f = os.path.abspath(f); d = app.Documents.Open(f)
        for t in d.TablesOfContents: t.Update()
        d.Fields.Update(); d.Save()
        d.SaveAs2(f[:-5] + ".pdf", FileFormat=17); print("pdf", f[:-5] + ".pdf", d.ComputeStatistics(2), "halaman"); d.Close(0)
finally: app.Quit()
