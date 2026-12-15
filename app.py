"""ROHIT EVENT – Flask backend. Bookings go straight to WhatsApp (no admin features)."""
import json, os, re, threading, urllib.parse
from datetime import date, datetime
from flask import Flask, jsonify, render_template, request

BASE = os.path.dirname(os.path.abspath(__file__))
REVIEWS_FILE = os.path.join(BASE, "data", "reviews.json")
STATIC_DIR = os.path.join(BASE, "public", "static")  # Vercel serves public/** from its CDN
WORK_DIR = os.path.join(STATIC_DIR, "images", "our-work")
LOCK = threading.Lock()

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path="/static")
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

BUSINESS = {
    "name": "ROHIT EVENT",
    "owner": "Mr. Rohit Kumar Prajapati",
    "role": "Founder & Event Organizer",
    "phone": "+91 7309312028",
    "tel": "+917309312028",
    "wa_number": "917309312028",
    "email": "rohitevent73093@gmail.com",
    "address": "Noorpur Kamalanagar, Prayagraj, Uttar Pradesh, India",
    "maps": "https://maps.app.goo.gl/jYeUDE2oH21aLaCz7?g_st=ac",
    "maps_embed": "https://www.google.com/maps?q=Noorpur+Kamalanagar+Prayagraj+Uttar+Pradesh+India&output=embed",
    "instagram": "https://www.instagram.com/rohit_events_73?fqnt=bWtsc3V5amp3Z2k2",
    "years": "5+",
}

def u(pid, w=900):
    return f"https://images.unsplash.com/photo-{pid}?auto=format&fit=crop&w={w}&q=70"

# Licensed stock photos (Unsplash licence). Replace any of them by editing this list.
IMG = {
    "dj": "1470229722913-7c0e2dbbafd3", "bass": "1429962714451-bb934ecdc4ec",
    "light": "1514525253161-7a46d19cd819", "laser": "1501386761578-eac5c94b800a",
    "wedding": "1519741497674-611481863552", "stage": "1464366400600-7168b8af9bc3",
    "flower": "1469371670807-013ccf25f16a", "floor": "1519225421980-715cb0215aed",
    "tent": "1478146896981-b80fe463b330", "baraat": "1530103862676-de8c9debad1d",
    "party": "1492684223066-81342ee5ff30", "venue": "1511795409834-ef04bbd61622",
}

# (title, icon, description). Photos come from static/images/services/<slug>.jpg
SERVICES = [
    ("DJ Sound System", "fa-compact-disc", "Powerful DJ floor setup with a professional console and speakers, tuned for your venue."),
    ("Bass Sound System", "fa-volume-high", "Deep, punchy bass and large speaker stacks for baraats, parties and open grounds."),
    ("Lighting", "fa-lightbulb", "Stage, mandap and ambient lighting that sets the mood for the whole function."),
    ("Laser Lighting", "fa-bolt", "SRP laser and beam lights placed to turn the dance floor into a show."),
    ("Wedding Decoration", "fa-ring", "Complete wedding styling from entrance to stage, planned around your theme."),
    ("Mandap Decoration", "fa-place-of-worship", "Beautifully decorated mandap for pheras and wedding rituals."),
    ("Jaimala Stage", "fa-masks-theater", "Elegant jaimala stage with flowers, lights and a setting made for photos."),
    ("Stage Decoration", "fa-star", "Stages for weddings, receptions and functions, built to look great in photos."),
    ("Suhagraat Room Decoration", "fa-heart", "Romantic bedroom decoration with flowers, lights and soft styling."),
    ("Flower Decoration", "fa-fan", "Fresh and artificial floral arrangements for stages, gates, mandaps and rooms."),
    ("Floor Decoration", "fa-border-all", "Floor designs, aisles and walkway styling that finish the look of your venue."),
    ("Tent House", "fa-tent", "Tents, pandals, seating and covered arrangements for events of any size."),
    ("Baraat Setup", "fa-people-group", "Sound, lights and arrangements that make the baraat a celebration."),
]
SERVICE_NAMES = [s[0] for s in SERVICES]
EVENT_TYPES = ["Wedding", "Engagement", "Birthday", "DJ Event", "Religious Function", "Private Party", "Other"]
CATEGORIES = ["DJ Setup", "Wedding Decoration", "Stage Decoration", "Lighting", "Baraat"]

GALLERY = [
    ("dj", "DJ booth with mixing console and crowd lights", ["DJ Setup"]),
    ("bass", "Large speaker stacks at a live event", ["DJ Setup"]),
    ("party", "Guests celebrating on a lit dance floor", ["DJ Setup", "Lighting"]),
    ("wedding", "Wedding ceremony decoration with flowers", ["Wedding Decoration"]),
    ("flower", "Floral decoration arrangement", ["Wedding Decoration"]),
    ("venue", "Elegantly decorated event venue", ["Wedding Decoration", "Stage Decoration"]),
    ("stage", "Stage with coloured lighting", ["Stage Decoration", "Lighting"]),
    ("light", "Concert lighting and light beams", ["Lighting"]),
    ("laser", "Laser light show over a crowd", ["Lighting"]),
    ("floor", "Decorated hall with floor styling", ["Wedding Decoration"]),
    ("tent", "Outdoor event arrangement under lights", ["Stage Decoration"]),
    ("baraat", "Festive procession celebration", ["Baraat"]),
]

EXTS = (".jpg", ".jpeg", ".png", ".webp")
IMG_DIR = os.path.join(STATIC_DIR, "images")

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def local_image(folder, name):
    """Return the URL of static/images/<folder>/<name>.(jpg|png|webp) if the file exists."""
    for ext in EXTS:
        if os.path.isfile(os.path.join(IMG_DIR, folder, name + ext)):
            return f"/static/images/{folder}/{name}{ext}" if folder else f"/static/images/{name}{ext}"
    return None

WORK_FOLDERS = {
    "dj-setup": "DJ Setup", "bass-sound": "Bass Sound", "lighting": "Lighting", "laser-lighting": "Laser Lighting",
    "wedding-decoration": "Wedding Decoration", "stage-decoration": "Stage Decoration",
    "flower-decoration": "Flower Decoration", "floor-decoration": "Floor Decoration",
    "tent-house": "Tent House", "baraat": "Baraat", "mandap-decoration": "Mandap Decoration",
    "jaimala-stage": "Jaimala Stage", "suhagraat-room-decoration": "Suhagraat Room Decoration",
}

def read_reviews():
    try:
        with open(REVIEWS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []

def clean(text, limit):
    return re.sub(r"\s+", " ", str(text or "")).strip()[:limit]

@app.route("/")
def index():
    services = [{"title": t, "icon": i, "img": local_image("services", slug(t)), "text": d} for t, i, d in SERVICES]
    gallery = [{"src": u(IMG[k], 900), "alt": a, "cats": c} for k, a, c in GALLERY]
    return render_template("index.html", b=BUSINESS, services=services, gallery=gallery,
                           categories=CATEGORIES, event_types=EVENT_TYPES,
                           hero=local_image("", "hero") or u(IMG["wedding"], 1800), og=u(IMG["wedding"], 1200),
                           owner_photo=local_image("", "rohit") or "/static/images/rohit.jpg")

@app.post("/api/booking")
def booking():
    d = request.get_json(silent=True) or {}
    errors = {}
    name, phone = clean(d.get("name"), 80), clean(d.get("phone"), 20)
    etype, venue = clean(d.get("event_type"), 40), clean(d.get("venue"), 200)
    budget, extra = clean(d.get("budget"), 40), clean(d.get("details"), 1000)
    services = [s for s in (d.get("services") or []) if s in SERVICE_NAMES]
    try:
        when = datetime.strptime(str(d.get("event_date")), "%Y-%m-%d").date()
        if when < date.today():
            errors["event_date"] = "Please choose today or a future date."
    except ValueError:
        when = None
        errors["event_date"] = "Please choose the event date."
    if len(name) < 2: errors["name"] = "Please enter your full name."
    if not re.fullmatch(r"\+?[0-9][0-9\s-]{8,14}", phone): errors["phone"] = "Enter a valid mobile number."
    if etype not in EVENT_TYPES: errors["event_type"] = "Please select an event type."
    if len(venue) < 3: errors["venue"] = "Please enter the venue or location."
    if not budget: errors["budget"] = "Enter your budget or choose Discuss Budget."
    if not services: errors["services"] = "Select at least one service."
    if errors:
        return jsonify(ok=False, errors=errors), 400
    msg = (
        "NEW EVENT BOOKING – ROHIT EVENT\n\n"
        f"Customer Name: {name}\nMobile Number: {phone}\nEvent Type: {etype}\n"
        f"Event Date: {when.strftime('%d %B %Y')}\nVenue: {venue}\nBudget: {budget}\n"
        f"Services Required: {', '.join(services)}\n"
        f"Additional Requirements: {extra or 'None'}\n\n"
        "Please contact this customer regarding the event booking."
    )
    url = f"https://wa.me/{BUSINESS['wa_number']}?text={urllib.parse.quote(msg)}"
    return jsonify(ok=True, url=url, message=msg)

@app.get("/api/reviews")
def reviews_list():
    return jsonify(read_reviews())

@app.post("/api/reviews")
def reviews_add():
    d = request.get_json(silent=True) or {}
    name, text = clean(d.get("name"), 60), clean(d.get("text"), 600)
    try:
        rating = int(d.get("rating"))
    except (TypeError, ValueError):
        rating = 0
    if len(name) < 2 or len(text) < 10 or rating not in range(1, 6):
        return jsonify(ok=False, error="Enter your name, a 1–5 rating and a review of at least 10 characters."), 400
    try:
        with LOCK:
            items = read_reviews()
            items.insert(0, {"name": name, "rating": rating, "text": text, "date": date.today().isoformat()})
            with open(REVIEWS_FILE, "w", encoding="utf-8") as f:
                json.dump(items[:200], f, ensure_ascii=False, indent=1)
    except OSError:  # read-only hosting (e.g. Vercel): nothing can be saved to disk
        return jsonify(ok=False, error="Reviews can’t be saved on this server right now. Please send your feedback on WhatsApp."), 503
    return jsonify(ok=True)

@app.get("/api/our-work")
def our_work():
    items = []
    if os.path.isdir(WORK_DIR):
        for root, _, files in os.walk(WORK_DIR):
            folder = os.path.basename(root)
            cat = WORK_FOLDERS.get(folder, "Other") if root != WORK_DIR else "Other"
            for f in sorted(files):
                if f.lower().endswith(EXTS):
                    rel = os.path.relpath(os.path.join(root, f), STATIC_DIR).replace(os.sep, "/")
                    items.append({"src": "/static/" + rel, "cat": cat,
                                  "alt": f"ROHIT EVENT {cat} work"})
    return jsonify(items)

@app.get("/robots.txt")
def robots():
    return "User-agent: *\nAllow: /\n", 200, {"Content-Type": "text/plain"}

@app.errorhandler(404)
def not_found(_):
    return render_template("404.html", b=BUSINESS), 404

@app.errorhandler(500)
def server_error(_):
    return render_template("404.html", b=BUSINESS), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
