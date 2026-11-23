"""PowerPoint COM: PPTX -> PDF + PNG per slide. python tools/pptx2pdf.py deck.pptx"""
import sys, os, win32com.client as w
f = os.path.abspath(sys.argv[1]); app = w.Dispatch("PowerPoint.Application")
p = app.Presentations.Open(f, WithWindow=False)
p.SaveAs(f[:-5] + ".pdf", 32); d = os.path.join(os.path.dirname(f), "png"); os.makedirs(d, exist_ok=True)
for i, s in enumerate(p.Slides, 1): s.Export(os.path.join(d, f"slide_{i:02d}.png"), "PNG", 1280, 720)
print("pdf ok", p.Slides.Count); p.Close(); app.Quit()
