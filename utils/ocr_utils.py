import pytesseract
from pdf2image import convert_from_path

def ocr_pdf(pdf_path, out_txt):
    images = convert_from_path(pdf_path)
    text = ""
    for img in images:
        text += pytesseract.image_to_string(img) + "\n"
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(text)
