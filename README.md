# Woodland Sawmills & Furniture website

Bilingual website (English and Malayalam), 16 pages, for Woodland Sawmills & Furniture, Mudapuram, Chirayinkeezhu, Thiruvananthapuram.

## What's here

- **The website itself** is at the top level: `index.html` (home), one folder per page (`about/`, `timber/`, `furniture/`, `wood-price-guide/`, `gallery/`, `delivery-areas/`, `contact/`), the Malayalam pages under `ml/`, and images, styles and scripts in `assets/`. These files can be uploaded as they are to any web host.
- **`_source/`** holds the generator that writes those pages. All page text is in `_source/content.py`; `_source/build.py` turns it into the website.

## To update the text

Change `_source/content.py`, then rebuild from the repository folder:

```
python3 _source/build.py .
```

The build replaces only the generated pages and `assets/`; it leaves `README.md`, `_source/` and Git files alone.

## Still needed before launch

- Owner to confirm which wood is in stock (Teak, Anjili and Mahogany are shown for now), opening hours, the Google Maps pin, and whether furniture is made in-house.
- Founder story for the About page (a placeholder note is visible there now).
- Real photos of the yard and furniture, or permission for the current ones.
- The domain name, so search-engine links and a sitemap can be added.
