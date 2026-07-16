from flask import Flask, request, render_template, make_response, redirect
import html
import re

app = Flask(__name__)

# In-memory storage for reviews
vulnerable_reviews = []
protected_reviews = []

# ──────────────────────────────────────────────
# VULNERABLE ROUTES (no sanitization at all)
# ──────────────────────────────────────────────

@app.route("/vulnerable", methods=["GET", "POST"])
def vulnerable():
    if request.method == "POST":
        name = request.form.get("name", "")
        rating = request.form.get("rating", "⭐⭐⭐⭐⭐ 5 stars")
        review = request.form.get("review", "")
        # ❌ RAW user input stored and rendered directly — XSS lives here!
        vulnerable_reviews.append({"name": name, "rating": rating, "review": review})
    return render_template("vulnerable.html", reviews=vulnerable_reviews)

@app.route("/clear_vulnerable")
def clear_vulnerable():
    vulnerable_reviews.clear()
    return redirect("/vulnerable")

# ──────────────────────────────────────────────
# PROTECTED ROUTES (sanitized + CSP headers)
# ──────────────────────────────────────────────

def sanitize(text):
    """Escape HTML special characters & strip dangerous patterns."""
    if text is None:
        return ""
    safe = html.escape(text, quote=True)
    # Extra: strip any remaining script/on* patterns (defence in depth)
    safe = re.sub(r'(?i)(javascript:|vbscript:|on\w+\s*=)', '', safe)
    return safe

@app.route("/protected", methods=["GET", "POST"])
def protected():
    if request.method == "POST":
        name = sanitize(request.form.get("name", ""))
        rating = sanitize(request.form.get("rating", "⭐⭐⭐⭐⭐ 5 stars"))
        review = sanitize(request.form.get("review", ""))
        # ✅ Sanitized input stored
        protected_reviews.append({"name": name, "rating": rating, "review": review})

    resp = make_response(render_template("protected.html", reviews=protected_reviews))
    # ✅ Content Security Policy header — blocks inline scripts entirely
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'none'; "
        "style-src 'self' https://fonts.googleapis.com; "
        "font-src https://fonts.gstatic.com;"
    )
    resp.headers["X-XSS-Protection"] = "1; mode=block"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp

@app.route("/clear_protected")
def clear_protected():
    protected_reviews.clear()
    return redirect("/protected")

# ──────────────────────────────────────────────
# HOME / LANDING PAGE
# ──────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True, port=5000)