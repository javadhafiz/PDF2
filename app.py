import os
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import tempfile
import pytesseract
from pdf2image import convert_from_path
from PyPDF2 import PdfReader
import docx
from ebooklib import epub

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = tempfile.gettempdir()
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


def pdf_to_text(pdf_path):
    text = ""
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            text += page.extract_text() or ""
    except:
        pass

    if not text.strip():
        images = convert_from_path(pdf_path)
        for img in images:
            text += pytesseract.image_to_string(img)
    return text


def docx_to_text(docx_path):
    doc = docx.Document(docx_path)
    return "\n".join([p.text for p in doc.paragraphs])


def text_to_epub(text, output_path):
    book = epub.EpubBook()
    book.set_identifier("docpdf-to-epub")
    book.set_title("Converted Document")
    book.set_language("en")

    c = epub.EpubHtml(title="Content", file_name="chap_01.xhtml", lang="en")
    c.content = f"<h1>Converted Document</h1><p>{text}</p>"
    book.add_item(c)
    book.spine = ["nav", c]

    epub.write_epub(output_path, book)


@app.route("/api/convert", methods=["POST"])
def convert_file():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    text = ""
    if filename.lower().endswith(".pdf"):
        text = pdf_to_text(filepath)
    elif filename.lower().endswith(".docx"):
        text = docx_to_text(filepath)
    else:
        return jsonify({"error": "Unsupported format"}), 400

    output_path = os.path.join(app.config['UPLOAD_FOLDER'], filename + ".epub")
    text_to_epub(text, output_path)

    return send_file(output_path, as_attachment=True, download_name="converted.epub")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
