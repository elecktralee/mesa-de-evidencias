import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mesa_pipeline import confrontar, tokens, norm

chunks = [{"pagina": 4, "secao": "Methods", "texto": "The sample included 250 adults and self efficacy increased after the intervention."},
          {"pagina": 7, "secao": "Results", "texto": "No significant difference was found between groups in anxiety scores."}]
assert confrontar("Self efficacy increased in 250 adults [1].", chunks)["estado"] == "consta_forte"
assert confrontar("Anxiety scores showed a significant difference between groups [2].", chunks)["estado"] in ("consta_diferente", "consta_parcial")
assert confrontar("Quantum entanglement improves photosynthesis in Martian algae [3].", chunks)["estado"] == "nao_localizado"
assert norm("Autoeficácia") == "autoeficacia"
print("ok")

# formatos: deteccao por magic, midia em DOCX, catalogo completo
import tempfile, zipfile
from formatos import detectar_formato, midia_embutida_zip, cobertura_catalogo, CATALOGO
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    (td/"a.emf").write_bytes(b"\x01\x00\x00\x00" + b"\x00"*36 + b" EMF" + b"\x00"*60)
    (td/"a.wmf").write_bytes(b"\xd7\xcd\xc6\x9a" + b"\x00"*40)
    (td/"a.eps").write_text("%!PS-Adobe-3.0 EPSF-3.0\n%%BoundingBox: 0 0 10 10\nshowpage\n")
    (td/"a.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00"*20)
    with zipfile.ZipFile(td/"a.docx", "w") as z:
        z.writestr("word/document.xml", "<w:document/>")
        z.writestr("word/media/image1.emf", b"x")
    assert detectar_formato(td/"a.emf") == "EMF"
    assert detectar_formato(td/"a.wmf") == "WMF"
    assert detectar_formato(td/"a.eps") == "EPS"
    assert detectar_formato(td/"a.png") == "PNG"
    assert detectar_formato(td/"a.docx") == "DOCX"
    assert midia_embutida_zip(td/"a.docx") == {"EMF": 1}
for f in ["EMF","WMF","EPS","PS","SVG","PNG","JPG","TIFF","GIF","BMP","WebP","JPEG2000","JBIG2","CCITT",
          "PDF-texto","PDF-escaneado","DOCX","ODT","LaTeX","XML-JATS","HTML","EPUB","MD",
          "MathML","LaTeX-formula","imagem-formula","tabela-desenhada","tabela-imagem","planilha-suplementar"]:
    assert f in CATALOGO, f
assert len(cobertura_catalogo()) == len(CATALOGO) >= 29
print("ok formatos")
