# ============================================================================
#  Potrzebne (jednorazowo):pip install "nbconvert[webpdf]"
# ============================================================================

import pathlib
import subprocess
import sys

import nbformat
from nbconvert import HTMLExporter
from nbconvert.preprocessors import ExecutePreprocessor, TagRemovePreprocessor

nb = nbformat.read("analiza_anova.ipynb", as_version=4)

ExecutePreprocessor(
    timeout=600,
    kernel_name="python3",
    startup_timeout=60
).preprocess(nb, {"metadata": {"path": "."}})

eksporter = HTMLExporter(exclude_input=True, exclude_input_prompt=True, exclude_output_prompt=True)
eksporter.register_preprocessor(TagRemovePreprocessor(remove_cell_tags={"bez_raportu"}, enabled=True),
                                enabled=True)
html, _ = eksporter.from_notebook_node(nb)
html = html.replace("<title>Notebook</title>", "<title>ANOVA – ceny mieszkań w czterech miastach</title>", 1)

styl_druku = """
<style>
@page { size: A4; margin: 12mm 12mm 14mm 12mm; }
@media print {
  .jp-Cell, .jp-Cell-outputWrapper, .jp-OutputArea, .jp-OutputArea-child,
  .jp-OutputArea-output, .jp-RenderedHTMLCommon, table {
      break-inside: auto !important; page-break-inside: auto !important; }
  tr, img { break-inside: avoid !important; page-break-inside: avoid !important; }
  h1, h2, h3, h4 { break-after: avoid !important; page-break-after: avoid !important; }
  .jp-OutputArea-output img { max-width: 100% !important; height: auto !important; }
  .jp-Cell { padding-top: 2px !important; padding-bottom: 2px !important; }
  /* szerokie tabele: mniejsza czcionka, zawijanie nagłówków, nic nie jest ucinane */
  .jp-OutputArea-output, .jp-RenderedHTMLCommon { overflow: visible !important; }
  .jp-RenderedHTMLCommon table { font-size: 8pt !important; table-layout: auto !important;
                                 max-width: 100% !important; }
  .jp-RenderedHTMLCommon th, .jp-RenderedHTMLCommon td {
      padding: 2px 4px !important; white-space: normal !important; word-break: normal !important; }
}
</style>
"""
html = html.replace("</head>", styl_druku + "</head>", 1)
# Opcjonalnie: lokalna kopia MathJax (gdy nie ma dostępu do internetu), np. MATHJAX_LOKALNY=/sciezka/MathJax.js
import os
if os.environ.get("MATHJAX_LOKALNY"):
    html = html.replace("https://cdnjs.cloudflare.com/ajax/libs/mathjax/2.7.7/latest.js",
                        pathlib.Path(os.environ["MATHJAX_LOKALNY"]).resolve().as_uri(), 1)
pathlib.Path("raport.html").write_text(html, encoding="utf-8")
print("Zapisano raport.html")

subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=False)
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    przegladarka = p.chromium.launch()
    strona = przegladarka.new_page()
    strona.goto(pathlib.Path("raport.html").resolve().as_uri(), wait_until="networkidle")
    strona.wait_for_timeout(5000)            # 5 s na narysowanie wzorów (MathJax)
    strona.pdf(path="raport.pdf", format="A4", print_background=True, prefer_css_page_size=True)
    przegladarka.close()
print("Zapisano raport.pdf")