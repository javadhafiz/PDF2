from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import os
import tempfile
from utils.converter import convert_to_epub

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return jsonify({"status": "running", "message": "DOC/PDF to EPUB Converter API"})

@app.route("/api/convert", methods=["POST"])
def convert():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    with tempfile.TemporaryDirectory() as tmpdir:
        input_path = os.path.join(tmpdir, file.filename)
        file.save(input_path)
        output_path = convert_to_epub(input_path, tmpdir)
        return send_file(output_path, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
