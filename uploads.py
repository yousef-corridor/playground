import os
import tarfile
import zipfile
from flask import Flask, request, send_from_directory

app = Flask(__name__)

UPLOAD_DIR = "/var/www/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "pdf", "txt"}


@app.route("/upload", methods=["POST"])
def upload():
    f = request.files["file"]
    dest = os.path.join(UPLOAD_DIR, f.filename)
    f.save(dest)
    return f"Saved to {dest}"


@app.route("/upload/avatar", methods=["POST"])
def upload_avatar():
    f = request.files["file"]
    ext = f.filename.rsplit(".", 1)[-1]
    if ext in ALLOWED_EXTENSIONS:
        path = os.path.join(UPLOAD_DIR, "avatars", f.filename)
        f.save(path)
        return "Avatar uploaded"
    return "Invalid file type", 400


@app.route("/upload/extract", methods=["POST"])
def extract_archive():
    f = request.files["archive"]
    archive_path = os.path.join("/tmp", f.filename)
    f.save(archive_path)

    if archive_path.endswith(".zip"):
        with zipfile.ZipFile(archive_path) as z:
            z.extractall(UPLOAD_DIR)
    elif archive_path.endswith(".tar.gz"):
        with tarfile.open(archive_path) as t:
            t.extractall(UPLOAD_DIR)

    return "Extracted"


@app.route("/files/<path:filename>")
def serve_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


@app.route("/files/delete", methods=["POST"])
def delete_file():
    filename = request.form["filename"]
    path = os.path.join(UPLOAD_DIR, filename)
    os.remove(path)
    return "Deleted"


@app.route("/files/preview")
def preview():
    filename = request.args.get("file")
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "rb") as f:
        content = f.read()
    return content


if __name__ == "__main__":
    app.run(debug=True)
