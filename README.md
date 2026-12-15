# ROHIT EVENT – Premium Event Website (Flask)

Customer bookings open WhatsApp (+91 7309312028) with a pre-filled message. The customer must press **Send** in WhatsApp. There are no admin features.

## Structure
```
app.py                 Flask backend (booking validation, reviews, our-work API)
requirements.txt
templates/             index.html, 404.html
public/static/css/style.css   Design system (black, champagne gold, ivory, beige)
public/static/js/main.js      Nav, gallery, lightbox, booking, reviews
public/static/images/rohit.jpg        <- ADD Mr. Rohit's real photo here
public/static/images/our-work/        <- ADD real event photos here (.jpg/.png/.webp)
data/reviews.json      Customer-submitted reviews (starts empty)
```

## Install & run
```
python -m venv venv
venv\Scripts\activate        # Windows   (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python app.py                # open http://localhost:5000
```
Production: `gunicorn app:app --bind 0.0.0.0:$PORT` (Render, Railway, VPS).

## Add real photos (easy way)
1. Service cards: put a photo in `public/static/images/services/` named like `dj-sound-system.jpg`, `wedding-decoration.jpg`, `floor-decoration.jpg` (see README.txt there). It replaces the stock photo automatically.
2. Gallery -> Our Work: put photos inside the matching folder in `public/static/images/our-work/` (`dj-setup`, `wedding-decoration`, `stage-decoration`, `lighting`, `floor-decoration`, `baraat`, ...). Filters appear automatically.
3. Hero background: save a wide photo as `public/static/images/hero.jpg`.
4. Owner photo: `public/static/images/rohit.jpg` (or .png/.webp).

## Add real photos (details)
* Save the owner photo as `public/static/images/rohit.jpg`. Until then a gold "RP" monogram shows.
* Drop real event photos into `public/static/images/our-work/`. They appear automatically under **Gallery → Our Work**.
* Stock photos (Unsplash licence) are listed in `app.py` (`IMG` dict). Change any ID to swap an image. If a stock image fails to load, a gold placeholder shows instead of a broken icon.

## Notes
* Reviews are shown as submitted and the site has no review moderation panel. Reviews are stored in `data/reviews.json`; delete an entry by editing that file.
* The page needs internet for fonts, icons, stock photos and the Google Map.

## Vercel
Static files live in `public/static/` (Vercel serves `public/**` from its CDN). `vercel.json` bundles them for the Python function. Vercel's disk is read-only, so customer reviews can't be saved there (the form shows a WhatsApp message instead).
