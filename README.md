# XSS Attack & Protection Demo
### E-Commerce Product Review — TechMart

A complete, presentation-ready Cross-Site Scripting (XSS) demo built with Python Flask. Designed for security education, live demos, and classroom use — it places a vulnerable version and a hardened version of the same page side by side so you can see attacks succeed and fail in real time.

---

## Table of Contents

1. [What This Demo Shows](#what-this-demo-shows)
2. [Project Structure](#project-structure)
3. [Setup & Run](#setup--run)
4. [Pages & Routes](#pages--routes)
5. [Demo Walkthrough](#demo-walkthrough)
6. [How the Vulnerability Works](#how-the-vulnerability-works)
7. [How the Protection Works](#how-the-protection-works)
8. [Security Headers Reference](#security-headers-reference)
9. [XSS Payload Quick Reference](#xss-payload-quick-reference)
10. [Requirements](#requirements)

---

## What This Demo Shows

Cross-Site Scripting (XSS) is one of the most common and dangerous web vulnerabilities (consistently in the OWASP Top 10). It occurs when an attacker injects malicious scripts into web pages that are then executed by other users' browsers.

This demo uses a fictional e-commerce product review form (TechMart's "ProBook X500 Laptop") to demonstrate:

- **Stored XSS** — malicious input is saved to an in-memory store and rendered for every visitor who loads the page
- **What an attack looks like** — alert boxes, cookie theft, page defacement, keylogger injection, forced redirects
- **Why it happens** — raw `{{ variable | safe }}` rendering in Jinja2 with no server-side sanitization
- **How to fix it** — `html.escape()`, removing the `| safe` filter, and layering a strict Content Security Policy

---

## Project Structure

```
xss_demo/
├── app.py                  # Flask application — routes, sanitization logic, CSP headers
├── requirements.txt        # Single dependency: Flask ≥ 3.0.0
├── README.md               # This file
├── templates/
│   ├── index.html          # Landing page — links to both demo pages
│   ├── vulnerable.html     # ❌ Renders raw user input via | safe — XSS lives here
│   └── protected.html      # ✅ Auto-escaped rendering + CSP headers
└── static/
    └── style.css           # Shared stylesheet for the protected page
```

### Key files explained

**`app.py`** contains four routes:

| Route | Method | Description |
|---|---|---|
| `/` | GET | Landing page |
| `/vulnerable` | GET, POST | Accepts and displays unescaped user input |
| `/clear_vulnerable` | GET | Clears the in-memory vulnerable review store |
| `/protected` | GET, POST | Sanitizes input, sets security response headers |
| `/clear_protected` | GET | Clears the in-memory protected review store |

**`templates/vulnerable.html`** renders review data with `{{ r.name | safe }}` and `{{ r.review | safe }}` — the `| safe` filter tells Jinja2 to skip its built-in auto-escaping and output raw HTML. Any `<script>` tag or event handler in user input executes immediately.

**`templates/protected.html`** renders the same data without `| safe` — just `{{ r.name }}` and `{{ r.review }}` — so Jinja2 auto-escapes all special HTML characters. Combined with server-side sanitization and CSP headers, scripts cannot execute even if the escaping were somehow bypassed.

---

## Setup & Run

### Prerequisites

- Python 3.8 or later
- pip

### Installation

```bash
# 1. Clone or unzip the project, then enter the folder
cd xss_demo

# 2. (Optional but recommended) Create a virtual environment
python -m venv venv

# Activate on macOS/Linux:
source venv/bin/activate

# Activate on Windows:
venv\Scripts\activate

# 3. Install the single dependency
pip install flask

# 4. Start the server
python app.py
```

The server starts on **http://localhost:5000** in debug mode.

> **Note:** The venv folder included in the zip contains a Windows-built environment (`Scripts/` instead of `bin/`, `.pyd` files). If you are on macOS or Linux, create a fresh virtual environment as shown above — or simply `pip install flask` globally.

---

## Pages & Routes

### `/` — Landing Page

The entry point. Explains the demo and provides two large buttons:

- **Launch Attack Demo →** goes to `/vulnerable`
- **Launch Secure Demo →** goes to `/protected`

### `/vulnerable` — The Attack Surface

A dark-themed product review page styled with a red warning banner. All input (name, rating, review text) is stored raw and rendered with `| safe`. The page includes a built-in "Demo Steps" panel with nine copy-paste-ready payloads organized from basic to advanced.

### `/protected` — The Hardened Version

Identical product review page, but green-themed and secured. Input is run through a `sanitize()` function before storage, and the Jinja2 template does not use `| safe`. Three HTTP security headers are attached to every response. The page shows the exact Python code used for protection and a table of all headers applied.

---

## Demo Walkthrough

Follow these steps for a live presentation. Steps 1–6 use the **Vulnerable Page**; steps 7–9 switch to the **Protected Page**.

### Basic Attacks (Vulnerable Page)

**Step 1 — Alert Popup**
In the Review field, paste:
```
<script>alert('XSS Attack Successful!')</script>
```
Click **Post Review 💀**. An alert box pops up immediately when the page re-renders.

**Step 2 — Cookie Theft Simulation**
```
<script>alert('Cookie: ' + document.cookie)</script>
```
The alert shows all cookies accessible to JavaScript from that origin. In a real attack, this content would be sent silently to an attacker's server instead of shown in an alert.

**Step 3 — Page Defacement**
```
<img src=x onerror="document.body.style.background='red'">
```
The entire page background turns red. This demonstrates that XSS is not limited to `<script>` tags — HTML event attributes like `onerror` are equally dangerous.

### Advanced Attacks (Vulnerable Page)

**Step 4 — Name Field Also Vulnerable**

Paste the same script into the **Your Name** field instead. Both the name and review fields feed through the same unescaped rendering pipeline.

**Step 5 — Keylogger Injection**
```
<script>document.addEventListener('keypress', function(e) { alert('Key pressed: ' + e.key); });</script>
```
After posting, type any character on the keyboard — an alert fires for each keypress. In a real attack the handler would silently transmit keystrokes to an external endpoint.

**Step 6 — Forced Redirect**
```
<script>window.location='https://example.com'</script>
```
The page immediately redirects anyone who views it — including future visitors, since the payload is stored server-side.

### Verification on the Protected Page (Steps 7–9)

Navigate to `/protected` and repeat any of the payloads above.

**Step 7** — Paste `<script>alert('XSS')</script>` into the Review field and submit. No alert fires. The review card displays the literal text `&lt;script&gt;alert('XSS')&lt;/script&gt;`.

**Step 8** — Paste `<img src=x onerror="alert('XSS')">` and submit. No alert, no red background. The tag is rendered as visible escaped text.

**Step 9** — Open DevTools → Network tab → select the `/protected` response → inspect the Response Headers to see the `Content-Security-Policy`, `X-XSS-Protection`, and `X-Content-Type-Options` headers applied to every response.

---

## How the Vulnerability Works

### The Jinja2 `| safe` filter

Jinja2 auto-escapes variables by default in HTML templates. `{{ variable }}` converts `<`, `>`, `&`, `"`, and `'` to their HTML entity equivalents so they render as text, not markup.

The `| safe` filter disables this protection and tells Jinja2 to trust the content and output it verbatim:

```jinja
{# ❌ BAD — attacker controls r.name and r.review #}
{{ r.name | safe }}
{{ r.review | safe }}
```

### No server-side sanitization

The vulnerable route stores whatever the browser sends:

```python
# ❌ BAD — app.py
@app.route("/vulnerable", methods=["GET", "POST"])
def vulnerable():
    if request.method == "POST":
        name   = request.form.get("name", "")
        rating = request.form.get("rating", "")
        review = request.form.get("review", "")
        # Raw input stored directly — no escaping, no validation
        vulnerable_reviews.append({"name": name, "rating": rating, "review": review})
    return render_template("vulnerable.html", reviews=vulnerable_reviews)
```

Because the input is stored (not just reflected), this is **Stored XSS** (also called Persistent XSS). Every user who loads the page after the payload has been submitted will trigger the script — not just the original attacker.

---

## How the Protection Works

The protected route applies three complementary defenses.

### 1. Server-side HTML escaping

```python
# ✅ GOOD — app.py
import html
import re

def sanitize(text):
    """Escape HTML special characters and strip dangerous patterns."""
    if text is None:
        return ""
    safe = html.escape(text, quote=True)   # < > & " ' → entities
    # Extra layer: strip any javascript: or on* patterns that survived escaping
    safe = re.sub(r'(?i)(javascript:|vbscript:|on\w+\s*=)', '', safe)
    return safe
```

`html.escape()` converts `<script>alert(1)</script>` into `&lt;script&gt;alert(1)&lt;/script&gt;` before it is stored. The browser renders that as visible text, never as markup.

### 2. Jinja2 auto-escaping (no `| safe`)

```jinja
{# ✅ GOOD — auto-escaping is on by default in Flask #}
{{ r.name }}
{{ r.review }}
```

Without `| safe`, Jinja2 escapes the stored value again at render time. Even if an attacker somehow wrote unescaped content directly to the store, the template would still neutralize it.

### 3. Content Security Policy and security headers

```python
resp = make_response(render_template("protected.html", reviews=protected_reviews))

resp.headers["Content-Security-Policy"] = (
    "default-src 'self'; "
    "script-src 'none'; "              # ← blocks ALL JavaScript, everywhere on the page
    "style-src 'self' https://fonts.googleapis.com; "
    "font-src https://fonts.gstatic.com;"
)
resp.headers["X-XSS-Protection"]      = "1; mode=block"
resp.headers["X-Content-Type-Options"] = "nosniff"
```

`script-src 'none'` instructs the browser to refuse to execute any JavaScript on the page — inline scripts, event attributes, and external scripts alike. This is the final safety net: even if a payload somehow bypassed both escaping layers, the browser itself would block execution.

---

## Security Headers Reference

| Header | Value | What it does |
|---|---|---|
| `Content-Security-Policy` | `default-src 'self'; script-src 'none'; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com;` | Whitelists allowed content sources; bans all JavaScript |
| `X-XSS-Protection` | `1; mode=block` | Enables the legacy browser XSS auditor (Chrome 78+/Edge removed it; still useful for older browsers) |
| `X-Content-Type-Options` | `nosniff` | Prevents the browser from MIME-sniffing a response away from the declared content type, stopping a class of injection via crafted file uploads |

---

## XSS Payload Quick Reference

All payloads below work on the **Vulnerable Page** and are neutralized on the **Protected Page**.

| Payload | Attack type | What you see |
|---|---|---|
| `<script>alert('XSS!')</script>` | Basic reflected/stored | Alert popup |
| `<script>alert(document.cookie)</script>` | Cookie theft (simulated) | Alert showing cookies |
| `<img src=x onerror="document.body.style.background='red'">` | DOM manipulation via event attribute | Red page background |
| `<script>document.addEventListener('keypress',e=>alert(e.key))</script>` | Keylogger | Alert on every keypress |
| `<script>window.location='https://example.com'</script>` | Forced redirect | Immediate page redirect |
| `<svg onload="alert('SVG XSS')">` | SVG-based XSS | Alert popup |
| `<details open ontoggle="alert('toggle XSS')">` | HTML5 event attribute | Alert on page load |

---

## Requirements

```
flask>=3.0.0
```

All other dependencies (Werkzeug, Jinja2, Click, itsdangerous, MarkupSafe) are installed automatically as Flask's transitive dependencies. No database, no external services, no API keys needed.

---

## Important Note

This application is intentionally insecure on the `/vulnerable` route. **Do not deploy it to a public server.** It is designed exclusively for local, controlled security education demonstrations.
