import os
from flask import redirect, render_template_string, request, session, url_for
from app import app

ACCESS_CODE = os.environ.get("APP_ACCESS_CODE")

@app.get("/health")
def health():
    return "ok", 200

@app.before_request
def require_demo_access():
    if request.endpoint in ("unlock", "health"):
        return None
    if not ACCESS_CODE:
        return "Demo access is not configured.", 503
    if session.get("demo_access"):
        return None
    return redirect(url_for("unlock"))

@app.route("/unlock", methods=["GET", "POST"])
def unlock():
    error = ""
    if request.method == "POST":
        if ACCESS_CODE and request.form.get("access_code", "") == ACCESS_CODE:
            session["demo_access"] = True
            return redirect("/")
        error = "Incorrect access code."
    return render_template_string("""<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Private Demo</title><style>body{font:16px Arial;max-width:520px;margin:50px auto;padding:0 18px;background:#f4f6fa}.card{background:white;padding:24px;border-radius:12px}input{padding:10px;width:100%;box-sizing:border-box}button{margin-top:12px;padding:10px 18px;background:#2056a5;color:white;border:0;border-radius:6px}</style></head><body><div class="card"><h1>Cloud File Storage Demo</h1><p>Enter the private demo access code to continue. Do not upload sensitive or personal files.</p><form method="post"><input type="password" name="access_code" required placeholder="Access code"><button>Continue</button></form><p>{{error}}</p></div></body></html>""", error=error)
