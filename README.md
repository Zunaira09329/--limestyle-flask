# LIMESTYLE — HTML, CSS, JavaScript + Python Flask

This is the Flask-backed version of the LIMESTYLE fashion store.

## Requirements
- Python 3.10 or newer
- Internet connection for first-time package installation

## Run on Windows (PowerShell)

1. Open this `LIMESTYLE-FLASK-FINAL` folder in VS Code.
2. Open Terminal → New Terminal.
3. Run these commands one by one:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, run this once in the same terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

4. Open `http://127.0.0.1:5000` in Chrome.

Do not double-click `templates/index.html`. Flask serves the pages through `app.py`.

## Where each technology is used
- **HTML:** `templates/` — page structure using Jinja templates.
- **CSS:** `static/css/style.css` — layout, colours and responsive styling.
- **JavaScript:** `static/js/main.js` — browser-side interactions.
- **Python Flask:** `app.py` — routes, cart actions, checkout and order confirmation.
- **SQLite database:** `models.py` — product and order tables. `limestyle.db` is created automatically on first run.

## Main routes
- `/` — product catalogue and search/filter
- `/product/<id>` — product detail
- `/cart` — shopping cart
- `/checkout` — customer details and Cash on Delivery order
- `/order/<order_number>` — order confirmation

The store seeds 8 demo products on first run. Orders are saved in the local SQLite database. This is a classroom/demo project; before public production use, add security hardening, CSRF protection, and a production WSGI server.
