import os
from pathlib import Path
from uuid import uuid4
from flask import Flask, flash, redirect, render_template_string, request, send_file, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-for-local-development")
UPLOAD_DIR = Path(os.getenv("LOCAL_UPLOAD_DIR", "uploads"))
UPLOAD_DIR.mkdir(exist_ok=True)
MAX_BYTES = 5 * 1024 * 1024
ALLOWED = {"pdf", "txt", "png", "jpg", "jpeg", "csv", "docx"}
USE_AZURE = os.getenv("STORAGE_MODE", "local").lower() == "azure"

def azure_container():
    from azure.storage.blob import BlobServiceClient
    conn = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    container_name = os.getenv("AZURE_STORAGE_CONTAINER", "user-files")
    if not conn:
        raise RuntimeError("Set AZURE_STORAGE_CONNECTION_STRING before using Azure mode.")
    client = BlobServiceClient.from_connection_string(conn).get_container_client(container_name)
    try:
        client.create_container()
    except Exception:
        pass
    return client

def allowed(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        f = request.files.get("file")
        if not f or not f.filename:
            flash("Choose a file first.")
            return redirect(url_for("index"))
        original = secure_filename(f.filename)
        if not allowed(original):
            flash("That file type is not allowed.")
            return redirect(url_for("index"))
        data = f.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            flash("File is larger than the 5 MB demo limit.")
            return redirect(url_for("index"))
        key = f"{uuid4().hex}_{original}"
        if USE_AZURE:
            container = azure_container()
            container.upload_blob(name=key, data=data, overwrite=False)
        else:
            (UPLOAD_DIR / key).write_bytes(data)
        flash(f"Uploaded {original}.")
        return redirect(url_for("index"))
    items = []
    if USE_AZURE:
        try:
            items = [{"name": b.name, "size": b.size} for b in azure_container().list_blobs()]
        except Exception as exc:
            flash(str(exc))
    else:
        items = [{"name": f.name, "size": f.stat().st_size} for f in UPLOAD_DIR.iterdir() if f.is_file()]
    return render_template_string(PAGE, items=items, mode="Azure Blob Storage" if USE_AZURE else "Local demo storage")

@app.route("/download/<path:key>")
def download(key):
    if USE_AZURE:
        blob = azure_container().get_blob_client(key)
        from io import BytesIO
        return send_file(BytesIO(blob.download_blob().readall()), as_attachment=True, download_name=key.split("_", 1)[-1])
    path = UPLOAD_DIR / key
    if not path.is_file() or path.parent.resolve() != UPLOAD_DIR.resolve():
        return "File not found", 404
    return send_file(path, as_attachment=True, download_name=key.split("_", 1)[-1])

@app.route("/delete/<path:key>", methods=["POST"])
def delete(key):
    if USE_AZURE:
        azure_container().delete_blob(key)
    else:
        path = UPLOAD_DIR / key
        if path.is_file() and path.parent.resolve() == UPLOAD_DIR.resolve():
            path.unlink()
    flash("File deleted.")
    return redirect(url_for("index"))

PAGE = """
<!doctype html><html><head><title>Cloud File Storage</title>
<style>body{font:16px Arial;max-width:850px;margin:40px auto;padding:0 18px;background:#f5f7fb;color:#202938}
.card{background:white;padding:22px;border-radius:12px;margin:16px 0;box-shadow:0 2px 10px #0001}
button{padding:8px 12px;border:0;border-radius:6px;background:#2056a5;color:white;cursor:pointer}
small{color:#536273}.file{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid #eee}
a{color:#2056a5}</style></head><body><h1>Cloud-Based File Storage</h1>
<p><b>Storage mode:</b> {{mode}} <small>(local mode works without an Azure account)</small></p>
<div class="card"><h3>Upload a file</h3><form method="post" enctype="multipart/form-data">
<input type="file" name="file" required><button>Upload</button></form>
<p><small>Allowed: PDF, TXT, PNG, JPG, CSV, DOCX. Maximum 5 MB.</small></p></div>
<div class="card"><h3>Your files</h3>{% for x in items %}
<div class="file"><span>{{x.name}} <small>({{x.size}} bytes)</small></span>
<span><a href="{{url_for('download',key=x.name)}}">Download</a>
<form style="display:inline" method="post" action="{{url_for('delete',key=x.name)}}" onsubmit="return confirm('Delete this file?')"><button>Delete</button></form></span></div>
{% else %}<p>No files uploaded yet.</p>{% endfor %}</div>
{% with msgs=get_flashed_messages() %}{% for m in msgs %}<p>{{m}}</p>{% endfor %}{% endwith %}
</body></html>
"""

if __name__ == "__main__":
    app.run(debug=True)
