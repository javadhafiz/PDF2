import os, pypandoc
from .ocr_utils import ocr_pdf

def convert_to_epub(input_path, tmpdir):
    ext = os.path.splitext(input_path)[1].lower()
    output_path = os.path.join(tmpdir, "output.epub")

    if ext == ".pdf":
        text_path = os.path.join(tmpdir, "ocr_text.txt")
        ocr_pdf(input_path, text_path)
        pypandoc.convert_file(text_path, "epub", outputfile=output_path)
    else:
        pypandoc.convert_file(input_path, "epub", outputfile=output_path)

    return output_path
