# Arvindhan Portfolio

The source of [arvindhan.com](https://arvindhan.com): IoT, web and Android projects, with a case study for each. It is a small Flask app with hand-written CSS and JavaScript, and no frontend framework or build step.

![Home page](static/img/og.png)

- A page for every project and skill, all written from the lists in `app.py`
- Four themes, and an animated wave-interference hero drawn in WebGL
- Self-hosted fonts, responsive images and content-hashed asset URLs that are cached for a year
- Canonical links, link previews, structured data, `robots.txt` and a generated `sitemap.xml`

## Run it

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open http://localhost:8082. In production, `Procfile` runs it with gunicorn.

## Where things live

| Path | What it is |
| --- | --- |
| `app.py` | Routes and all site content: projects, skills, timeline, certifications, books |
| `templates/base.html` | Shared head, nav, theme menu and footer |
| `templates/index.html`, `project.html`, `skill.html`, `404.html` | The page types |
| `static/css/style.css` | Styles and the four themes (`data-theme`) |
| `static/js/main.js` | Theme switching, scroll effects, skill filter, pointer effects |
| `static/js/field.js` | The hero's interactive wave-interference background |
| `static/js/transitions.js` | The animation between the project list and project pages |
| `static/js/gallery.js` | The screenshot viewer on project pages |
| `static/fonts/` | Funnel Display, Funnel Sans and JetBrains Mono (latin) |
| `static/img/` | Optimised WebP screenshots and the social preview image |

## Editing content

Change the lists in `app.py`. To add a project, add an entry to `projects` and put a 1600px wide WebP screenshot in `static/img/`, with `-800` and `-320` copies beside it for phones and thumbnails (without them the full image is used). Each project sets its own palette: `color` (card and page header background), `ink` (text on it), `highlight` (accents on it), and `accent_light` / `accent_dark` (the page's accent on light and dark themes). Keep text at 4.5:1 contrast or better against whatever it sits on.

The public address is `SITE_URL` in `app.py`. It is used for canonical links and the sitemap, so change it if you reuse this code.

The animations respect `prefers-reduced-motion`, and all content stays visible with JavaScript turned off.

## License

MIT
