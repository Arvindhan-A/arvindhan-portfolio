import hashlib
from functools import lru_cache
from pathlib import Path

from flask import Flask, Response, abort, render_template, request

app = Flask(__name__)

# One public address, whatever hostname the request came in on.
SITE_URL = "https://arvindhan.com"
STATIC = Path(app.static_folder)


@lru_cache(maxsize=None)
def file_version(filename):
    """Short content hash, so a changed file gets a new URL and can be cached for a year."""
    path = STATIC / filename
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10] if path.is_file() else None


@app.url_defaults
def add_file_version(endpoint, values):
    if endpoint == "static" and "v" not in values:
        version = file_version(values.get("filename", ""))
        if version:
            values["v"] = version


def sized(image, width):
    """img/a.webp -> img/a-800.webp"""
    stem, _, ext = image.rpartition(".")
    return f"{stem}-{width}.{ext}"


def srcset(image):
    """Smaller copy for phones and cards, full size for large screens."""
    small = sized(image, 800)
    full = f"{app.url_for('static', filename=image)} 1600w"
    if not (STATIC / small).is_file():
        return full
    return f"{app.url_for('static', filename=small)} 800w, {full}"


def thumb(image):
    small = sized(image, 320)
    return small if (STATIC / small).is_file() else image


@app.context_processor
def template_helpers():
    return {"site_url": SITE_URL, "srcset": srcset, "thumb": thumb}


@app.after_request
def response_headers(response):
    if response.status_code == 200 and request.endpoint == "static":
        if "v" in request.args or request.path.startswith("/static/fonts/"):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    elif response.status_code == 200:
        response.headers["Cache-Control"] = "public, max-age=0, s-maxage=300, must-revalidate"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

projects = [
    {
        "slug": "gaia-sentinel",
        "name": "Gaia Sentinel",
        "tag": "FLAGSHIP",
        "image": "img/gaiasentinel.webp",
        "color": "#067a4a", "ink": "#f3ffe9", "highlight": "#d2ff4d",
        "accent_light": "#03733f", "accent_dark": "#4dffa0",
        "url": "https://gaiasentinel.online",
        "cofounder": "Abinaav K (Founder & Head of Engineering)",
        "desc": "Environmental monitoring using IoT sensor networks. Custom hardware reads air and water quality in real time and sends an alert when a reading turns unsafe.",
        "long_desc": "Gaia Sentinel is an environmental intelligence platform we started as a school project. The idea was simple: conventional environmental monitoring is slow. Lab tests take 48-72 hours, and by the time contamination is confirmed the damage is done. We built sensor nodes that detect unsafe conditions in sub-second latency and alert you instantly.\n\nThe platform monitors PM2.5, PM10, NO2, carbon monoxide, TDS, pH, and water temperature. Data flows from hardware nodes through our Python/Flask backend into a real-time WebGL dashboard. We won first place at Robo Genesis in December 2025 for this.\n\nRight now we're working on a HEPA Purification Node — it doesn't just measure pollution, it actively cleans the air when thresholds are crossed. 100 cubic meters per hour, industrial-grade HEPA-13 filter with activated carbon.",
        "features": [
            "Air quality monitoring — PM2.5, PM10, NO2, CO via laser-scattering sensors",
            "Water quality monitoring — TDS, pH, turbidity analysis",
            "Intelligent alert system — Low / Medium / Critical classification with SMS and email",
            "Real-time WebGL dashboard with CSV/JSON export",
            "Multi-platform: web console, mobile responsive, REST API",
            "AES-256 encryption, role-based access control, GDPR compliant",
            "Store-and-forward: nodes cache data locally for 30 days if internet drops",
        ],
        "hardware": [
            "Air Node — MQ135, MQ7, MQ2, MQ4, MQ6, DHT22 sensors. 5G & LoRaWAN mesh. IP67 weatherproof.",
            "Water Node — TDS and water temperature sensors. IP68 fully submersible. 2+ year probe life.",
            "Drone Attachment — < 150g modular payload. Universal DJI/Autel mount. Real-time 3D pollution heatmapping.",
            "HEPA Purification Node — 100 m3/hour capacity. AI-autonomous activation. Industrial HEPA-13 + activated carbon.",
        ],
        "roadmap": [
            "Oct 2025 — Project inception",
            "Nov 2025 — Prototype alpha",
            "Dec 2025 — Won 1st Prize at Robo Genesis",
            "Jan 2026 — HEPA Node launch",
            "Jun 2026 — Global mesh network with satellite uplinks",
            "2027 — Predictive AI 2.0 for smart cities",
        ],
        "tech": ["Python", "Flask", "Celery", "PostgreSQL", "Socket.IO", "ESP32", "Docker", "Redis", "LoRaWAN"],
        "role": "Co-founder, Lead UI/UX, Hardware Prototyping",
        "status": "Live — Growing",
    },
    {
        "slug": "c12-tracker",
        "name": "C12 Tracker",
        "tag": "EDTECH",
        "image": "img/studytracker.webp",
        "color": "#ffb81c", "ink": "#1d1405", "highlight": "#8f1d00",
        "accent_light": "#a84f00", "accent_dark": "#ffc53d",
        "url": "https://c12tracker.gaiasentinel.online",
        "desc": "Study tracker for CBSE Class 9-12. Track what you've studied, what needs revision, and exam readiness.",
        "long_desc": "I built this for myself first. In Class 12 it is hard to keep track of the syllabus across every subject: which chapters are done, what needs revision, and how ready you are for the board exams.\n\nC12 Tracker answers all of that. Sign in with Google or email. Mark chapters as complete by subject. The app tracks revision cycles, so it knows when you last reviewed a chapter and reminds you before you forget it. Exam readiness is shown as a percentage for each subject, so weak areas are easy to spot.\n\nBuilt with Flask and PostgreSQL. First month free for new users.",
        "features": [
            "Google and email sign-in",
            "Chapter completion tracking by subject",
            "Revision cycle tracking with smart nudges",
            "Exam readiness percentage by subject",
            "Clean study dashboard",
        ],
        "tech": ["Flask", "PostgreSQL", "JavaScript", "Google Auth"],
        "role": "Full-stack — designed and built the whole thing",
        "status": "Live — First month free",
    },
    {
        "slug": "gaia-transfer",
        "name": "Gaia Transfer",
        "tag": "FILE TRANSFER",
        "image": "img/transfer.webp",
        "color": "#5a24e6", "ink": "#ffffff", "highlight": "#ffb3ec",
        "accent_light": "#5a24e6", "accent_dark": "#b89cff",
        "url": "https://transfer.gaiasentinel.online",
        "desc": "Send files browser-to-browser. No server stores anything. AES-256 encrypted, peer-to-peer.",
        "long_desc": "Most file transfer services upload your file to their server first. Gaia Transfer does not. Your file is AES-256 encrypted in your browser before it even leaves your device. The connection between sender and receiver is peer-to-peer through WebRTC — direct from browser to browser, so we cannot see your files.\n\nNo account needed for quick transfers. You get a word-pair code (like 'blue-elephant'), share it with the person you're sending to, they enter it, and the file transfers directly. If you want an account, you get a custom @username, contact list, and transfer history.\n\nThree modes: Guest (instant, no sign-up), Login (permanent code, history), Sign Up (free account, custom username).",
        "features": [
            "AES-256 encryption — encrypted in-browser before leaving your device",
            "Peer-to-peer via WebRTC — no upload/download delay, no server storage",
            "Guest mode with word-pair codes — no tracking, no account needed",
            "Account mode with custom @username, contacts, and transfer history",
            "No file size limit (constrained only by browser memory)",
        ],
        "tech": ["JavaScript", "WebRTC", "AES-256 Cryptography", "WebSocket"],
        "role": "Full-stack — encryption logic and WebRTC setup",
        "status": "Live — Guest and account modes",
    },
    {
        "slug": "shxlxw-music",
        "name": "Shxlxw Music",
        "tag": "MUSIC",
        "image": "img/shxlxw/home-rose.webp",
        "color": "#14090b", "ink": "#f4ebed", "highlight": "#ffa8b7",
        "accent_light": "#d80e2f", "accent_dark": "#ffa8b7",
        "url": "https://music.arvindhan.com",
        "desc": "My own music streaming service: a native Android app and a web player, running on my home server.",
        "long_desc": "I wanted a polished streaming experience for music I own, so I built one. Shxlxw Music runs on my home server: Navidrome holds the library, and a Node server in front of it handles accounts, playlists and casting. The web player lives at music.arvindhan.com.\n\nThe Android app is written in Kotlin with Jetpack Compose and Media3. It signs in with a username and password, streams from the server, shows synced lyrics you can tap to seek, and casts to a TV with Chromecast. It also speaks plain Subsonic, so it works with any Navidrome server, not just mine.",
        "features": [
            "Native Android app — Kotlin, Jetpack Compose, Media3 playback",
            "Web player at music.arvindhan.com with a wide desktop layout",
            "Synced lyrics with tap-to-seek",
            "Playlists: create, reorder, rename and delete",
            "Chromecast support from the Now Playing screen",
            "Invite-only sign-up with profiles and an admin screen",
            "Works with any Subsonic / Navidrome server",
        ],
        "tech": ["Kotlin", "Jetpack Compose", "Media3", "Node.js", "Navidrome", "Subsonic API"],
        "gallery_note": "The web player at music.arvindhan.com in each of its colour themes. Album art and artist photos are blurred.",
        "gallery": [
            {"src": "img/shxlxw/home-rose.webp", "screen": "Home", "theme": "Rose", "swatch": "#ffa8b7"},
            {"src": "img/shxlxw/albums-violet.webp", "screen": "Albums", "theme": "Violet", "swatch": "#d6a8ff"},
            {"src": "img/shxlxw/tracks-ocean.webp", "screen": "Tracks", "theme": "Ocean", "swatch": "#a8dcff"},
            {"src": "img/shxlxw/home-forest.webp", "screen": "Home", "theme": "Forest", "swatch": "#a8ffcf"},
            {"src": "img/shxlxw/library-amber.webp", "screen": "Library", "theme": "Amber", "swatch": "#ffd2a8"},
            {"src": "img/shxlxw/sign-in.webp", "screen": "Sign in", "theme": "Default", "swatch": "#ffa3b5"},
        ],
        "role": "Full-stack — Android app, web player and server",
        "status": "Live — music.arvindhan.com",
    },
    {
        "slug": "astle-study",
        "name": "Astle Study",
        "tag": "ANDROID",
        "image": "img/astle-study.webp",
        "color": "#d8f06c", "ink": "#111111", "highlight": "#3d5a00",
        "accent_light": "#4a6b00", "accent_dark": "#d8f06c",
        "url": "https://study.astle.store",
        "desc": "Native Android app for StudyNest, a study chat with groups, voice calls and screen sharing.",
        "long_desc": "StudyNest is a study chat: direct messages, study groups, shared files, to-dos and exam lists, and voice calls for studying together. Astle Study is its native Android app, built from scratch in Kotlin and Jetpack Compose.\n\nThe app covers almost everything the web version does: chats and groups with replies, reactions, polls and attachments, a files library per group, and peer-to-peer voice calls over WebRTC with screen sharing. A background service keeps the connection alive so calls and messages ring through. The design is a clean white-and-lime look with a bottom bar for Chats, Groups, Calls and You.",
        "features": [
            "Chats and study groups — replies, reactions, polls, pins, attachments",
            "Peer-to-peer voice calls over WebRTC, with screen sharing",
            "Group info: members, to-dos, exams, files library and invites",
            "Incoming-call ringing and notifications via a foreground service",
            "Custom sign-in and sign-up screens",
            "Bottom navigation: Chats, Groups, Calls, You",
        ],
        "tech": ["Kotlin", "Jetpack Compose", "OkHttp", "WebSocket", "WebRTC"],
        "role": "Android app — design and development",
        "status": "In development — Android builds",
    },
    {
        "slug": "sandipani",
        "name": "Sandipani Vidyalaya",
        "tag": "SCHOOL",
        "image": "img/sandipani.webp",
        "color": "#0a3dd6", "ink": "#ffffff", "highlight": "#ffdc4d",
        "accent_light": "#0a3dd6", "accent_dark": "#7ba4ff",
        "url": "https://sandipani2.gaiasentinel.online",
        "desc": "Official website for my school. CBSE affiliated, Nursery to Grade XII.",
        "long_desc": "My school did not have a proper website, so we built one. Sandipani Vidyalaya is a CBSE affiliated school (No. 1931521) in Chennai, run by SASTRA Trust. Nursery to Grade XII, with Science, Commerce, and Humanities streams at the senior secondary level.\n\nI developed the full site with Abinaav: admissions page with 2026-27 registration, curriculum breakdown from PreKG to Senior Secondary, fee structure, faculty directory, events calendar, and the CBSE mandate documentation. The campus is 3220 m2 with dedicated science labs, computer labs, sports facilities, and performing arts studios.\n\nThe school motto is 'Gnanam Param Balam' — Knowledge is the Supreme Power. The school uses the site for admissions and communications.",
        "features": [
            "Full admissions system for 2026-27 academic year",
            "Curriculum breakdown: PreKG, Primary (I-V), Middle (VI-VIII), Secondary (IX-X), Senior Sec (XI-XII)",
            "Fee structure and online fee payment integration",
            "Faculty directory with subject specializations",
            "Events calendar with news and announcements",
            "Campus gallery with facilities showcase",
        ],
        "tech": ["HTML", "CSS", "JavaScript"],
        "role": "Co-developer with Abinaav K",
        "status": "Live — Official school website",
    },
    {
        "slug": "sri-krishna",
        "name": "Sri Krishna Enterprises",
        "tag": "BUSINESS",
        "image": "img/srikrishnarnterprises.webp",
        "color": "#d10f2b", "ink": "#fff8ec", "highlight": "#ffec8a",
        "accent_light": "#c80d28", "accent_dark": "#ff6478",
        "url": "https://srikrishnas.store",
        "desc": "Website for a silk and traditional fabrics showroom in Vadapalani, Chennai.",
        "long_desc": "Sri Krishna Enterprises has been selling premium silks and traditional fabrics in Vadapalani since 1995. Family-run business, pure silk specialists. They had more than 2000 blouse varieties and no online presence.\n\nI designed and built a site that presents their range. The collection page showcases matching blouse materials, traditional silk sarees, and premium fabrics with real photos from the showroom. Located near Murugan Temple in Vadapalani, Chennai 600026. Contact info with WhatsApp integration, phone number, and Instagram link.\n\nThe design is clean: a large hero image, collection categories (Tangible Heritage, with its Touch, Craft and Space philosophy), and a full showroom address with Google Maps directions.",
        "features": [
            "Full collection showcase with 2000+ varieties",
            "Traditional silk sarees and blouse materials",
            "WhatsApp integration for orders",
            "Google Maps directions to showroom",
            "Instagram link for latest arrivals",
        ],
        "tech": ["HTML", "CSS", "JavaScript"],
        "role": "Full design and development",
        "status": "Live — srikrishnas.store",
    },
    {
        "slug": "deploy",
        "name": "Deploy (ATS)",
        "tag": "PLATFORM",
        "image": "img/deploy.webp",
        "color": "#00c9a0", "ink": "#04201a", "highlight": "#07463a",
        "accent_light": "#00705f", "accent_dark": "#2df2c4",
        "url": "https://deploy.gaiasentinel.online",
        "desc": "Our original deployment platform. It detects your framework and puts your app online.",
        "long_desc": "This was the first version of our hosting platform, before Gaia Cloud. Same core idea: push your repo, auto-detect the framework, deploy in under 60 seconds. Six frameworks supported (Flask, Django, FastAPI, Express, Next.js, static HTML). Free PostgreSQL provisioning. Free subdomains.\n\nIt has a simpler interface than Gaia Cloud, with no cold starts on the free tier, resource isolation with cgroups and real-time deploy logs.",
        "features": [
            "Auto framework detection — 6 frameworks",
            "PostgreSQL provisioning in seconds",
            "Free subdomain per deployment",
            "cgroup resource isolation",
            "Real-time deploy logs",
            "No cold starts on free tier",
        ],
        "tech": ["Python", "Docker", "Nginx", "PostgreSQL"],
        "role": "Original architect",
        "status": "Live — Legacy platform",
    },
]


def title_lines(name, max_single_line=14):
    """Split long names at the most balanced space, so a title wraps the same everywhere."""
    words = name.split()
    if len(name) <= max_single_line or len(words) < 2:
        return [name]
    splits = [(' '.join(words[:i]), ' '.join(words[i:])) for i in range(1, len(words))]
    return list(min(splits, key=lambda pair: max(len(pair[0]), len(pair[1]))))


def readable_on(hex_color):
    """Black or white text, whichever is easier to read on this colour."""
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return "#ffffff" if 1.05 / (luminance + 0.05) >= (luminance + 0.05) / 0.05 else "#0c0c0c"


for project in projects:
    project["title_lines"] = title_lines(project["name"])
    project["accent_light_ink"] = readable_on(project["accent_light"])
    project["accent_dark_ink"] = readable_on(project["accent_dark"])


skills = [
    {
        "name": "Python", "slug": "python", "cat": "Backend",
        "desc": "Automation scripts, data analysis, and backend services.",
        "long_desc": "Python is my primary language. I use it for everything from backend web services to sensor data processing to automation scripts. Flask is my go-to framework, and I use NumPy/SciPy for physics simulations and data analysis. Most of my projects have a Python backend.",
        "used_in": ["gaia-sentinel", "c12-tracker"],
        "details": ["Flask web apps and REST APIs", "Sensor data processing and threshold logic", "Automation scripts for deployment", "Data analysis with NumPy and Pandas"],
    },
    {
        "name": "Flask", "slug": "flask", "cat": "Backend",
        "desc": "REST APIs and full-stack web apps.",
        "long_desc": "Flask is my framework of choice. I've used it for Gaia Sentinel's backend, Gaia Cloud's deployment engine, C12 Tracker, and several other projects. It's lightweight enough that I understand every part of my stack, and flexible enough to build anything from a simple API to a full platform.",
        "used_in": ["gaia-sentinel", "c12-tracker"],
        "details": ["RESTful API design with proper endpoints", "Database integration with SQLAlchemy and raw PostgreSQL", "Authentication with session management", "WebSocket integration via Flask-SocketIO"],
    },
    {
        "name": "HTML5", "slug": "html5", "cat": "Frontend",
        "desc": "Semantic structure for modern web.",
        "long_desc": "Every project starts with clean HTML. Semantic markup, accessibility, and structure. From the Sandipani Vidyalaya school website to Sri Krishna Enterprises — all hand-written HTML, no bloated frameworks.",
        "used_in": ["sandipani", "sri-krishna", "gaia-sentinel"],
        "details": ["Semantic HTML5 elements", "Form design and validation", "SEO-friendly markup", "Jinja2 templating with Flask"],
    },
    {
        "name": "CSS3", "slug": "css3", "cat": "Frontend",
        "desc": "Styling, animations, responsive layouts.",
        "long_desc": "I design and code all my UI by hand. Custom themes, CSS variables for theming systems, responsive layouts, subtle animations. My art background (5+ years at Global Art) directly influences how I approach visual design. No Bootstrap, no Tailwind — I write my own CSS.",
        "used_in": ["gaia-sentinel", "sandipani", "sri-krishna"],
        "details": ["CSS custom properties for theming (4 themes on this portfolio)", "Responsive layouts with CSS Grid and Flexbox", "Smooth animations with cubic-bezier easing", "Glassmorphism and modern UI patterns"],
    },
    {
        "name": "JavaScript", "slug": "javascript", "cat": "Frontend",
        "desc": "Interactive logic and dynamic content.",
        "long_desc": "Vanilla JavaScript — no React, no Vue. I write plain JS for interactivity: form handling, API calls, DOM manipulation, WebSocket connections. For Gaia Transfer, I built the entire WebRTC peer-to-peer connection logic in vanilla JS.",
        "used_in": ["gaia-sentinel", "gaia-transfer"],
        "details": ["WebRTC for peer-to-peer file transfer (Gaia Transfer)", "Real-time dashboard updates via WebSocket", "Form validation and dynamic UI", "API integration and fetch calls"],
    },
    {
        "name": "Kotlin", "slug": "kotlin", "cat": "Mobile",
        "desc": "Native Android apps with Jetpack Compose.",
        "long_desc": "I build native Android apps in Kotlin with Jetpack Compose. Shxlxw Music streams from my home server with Media3, and Astle Study brings chats, groups and voice calls to Android.",
        "used_in": ["shxlxw-music", "astle-study"],
        "details": ["Interfaces built in Jetpack Compose", "Media3 playback, synced lyrics and Chromecast (Shxlxw Music)", "Voice calls and screen sharing over WebRTC (Astle Study)", "Foreground services for incoming calls and messages"],
    },
    {
        "name": "ESP32", "slug": "esp32", "cat": "IoT",
        "desc": "Firmware, sensor integration, hardware.",
        "long_desc": "The ESP32 is the brain behind every Gaia Sentinel sensor node. I write firmware that reads from MQ-series gas sensors, TDS probes, and DHT22 temperature/humidity sensors. Data gets transmitted over WiFi or LoRaWAN to our backend.",
        "used_in": ["gaia-sentinel"],
        "details": ["MQ135, MQ7, MQ2, MQ4, MQ6 gas sensor integration", "TDS and water temperature probe reading", "LoRaWAN mesh networking between nodes", "Low-power sleep modes for solar-powered nodes"],
    },
    {
        "name": "PostgreSQL", "slug": "postgresql", "cat": "Database",
        "desc": "Schema design and data management.",
        "long_desc": "PostgreSQL is my database of choice. I use it for Gaia Sentinel's sensor data storage, C12 Tracker's study progress, and Gaia Cloud's user and deployment management. Comfortable with both raw SQL and ORM patterns.",
        "used_in": ["gaia-sentinel", "c12-tracker"],
        "details": ["Schema design with proper normalization", "Time-series data storage for sensor readings", "User authentication and role management", "Database provisioning automation (Gaia Cloud)"],
    },
    {
        "name": "Arduino/C++", "slug": "arduino", "cat": "IoT",
        "desc": "Low-level peripheral control.",
        "long_desc": "Before switching to MicroPython on the ESP32, I wrote Arduino sketches for sensor control. Comfortable with C++ for low-level hardware — reading analog sensors, GPIO pins, I2C/SPI communication, and interrupt handlers.",
        "used_in": ["gaia-sentinel"],
        "details": ["Analog sensor reading with ADC", "GPIO control for actuators and LEDs", "I2C/SPI communication protocols", "Interrupt-driven data collection"],
    },
    {
        "name": "Git/GitHub", "slug": "git", "cat": "DevOps",
        "desc": "Version control and collaboration.",
        "long_desc": "Every project lives on GitHub. Branches, pull requests, proper commit messages. For collaborative projects like Sandipani Vidyalaya (with Abinaav), we coordinate through GitHub. Gaia Cloud integrates with GitHub for auto-deployment.",
        "used_in": ["sandipani"],
        "details": ["Branch-based workflow with pull requests", "GitHub integration for CI/CD (Gaia Cloud)", "Collaborative development with teammates", "Proper commit history and documentation"],
    },
]


@app.route('/')
def index():
    certs = [
        "IITM Electronic Systems (6-week intensive)",
        "IITM Data Science (6-week intensive)",
        "Hindi Proficiency Certification",
        "Computer Science Basics",
        "Tech Team Member — Sandipani Vidyalaya",
        "Global Art Certification (5+ years)",
    ]
    books = [
        {"title": "The Inheritance Games", "author": "Jennifer Lynn Barnes", "quote": "Every problem has a solution if you look at it from the right angle."},
        {"title": "Dune", "author": "Frank Herbert", "quote": "The ecology, politics, technology — it all connects. World-building done right."},
        {"title": "Sapiens", "author": "Yuval Noah Harari", "quote": "Understanding where we came from changes how you think about where tech is going."},
        {"title": "The Silent Patient", "author": "Alex Michaelides", "quote": "Questioning assumptions. Same skill you need when debugging."},
        {"title": "Beach Read", "author": "Emily Henry", "quote": "Sometimes you need a good narrative to reset the creative brain."},
        {"title": "Atomic Habits", "author": "James Clear", "quote": "Small changes, big results. Applies to coding and studying equally."},
        {"title": "Project Hail Mary", "author": "Andy Weir", "quote": "Science problem-solving at its best. Made me want to build more things."},
        {"title": "The Alchemist", "author": "Paulo Coelho", "quote": "The journey matters more than the destination. Cliche but true."},
    ]
    roles = [
        {
            "org": "Bridge The Gap Robotics",
            "title": "Secretary — Chennai Chapter",
            "badge": "Leadership",
            "desc": "I run operations for the Chennai chapter: coordinating workshops, managing outreach and giving more students hands-on experience with robotics. Bridge The Gap works to make robotics education accessible to students who wouldn't otherwise get the chance.",
        },
        {
            "org": "Sandipani Vidyalaya",
            "title": "Tech Team Member",
            "badge": "School",
            "desc": "Official member of the school tech committee. I manage digital systems, handle technical logistics for events, and built the school's official website.",
        },
    ]
    timeline = [
        {"year": "2025-26", "title": "Bridge The Gap Robotics — Chennai Chapter Secretary", "desc": "Running chapter operations, coordinating robotics workshops and outreach events across Chennai."},
        {"year": "2025-26", "title": "Class 12", "desc": "Focused on physics and mathematics, alongside prototyping and Olympiad preparation."},
        {"year": "2026", "title": "IITM Electronic Systems", "desc": "6-week course on circuit design, op-amps, and embedded logic."},
        {"year": "2025", "title": "IITM Data Science", "desc": "6-week course on statistics, ML basics, and Python analytics."},
        {"year": "2025", "title": "GAIA Sentinel — 1st Place", "desc": "Won the school project competition. The IoT drone project that started everything."},
        {"year": "2023", "title": "Class 10 — 476/500", "desc": "Completed at Jawahar Vidyalaya with 95.2%."},
    ]
    collaborators = [
        {"name": "Abinaav K", "url": "https://abinaavk.com"},
        {"name": "Gokul", "url": "https://gokul.gaiasentinel.online"},
    ]
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Arvindhan",
        "url": f"{SITE_URL}/",
        "description": "Class 12 student in Chennai building IoT systems, web platforms and Android apps.",
        "knowsAbout": ["Physics", "Internet of Things"] + [s["name"] for s in skills],
        "sameAs": ["https://github.com/Arvindhan-A", "https://www.linkedin.com/in/arvindhan-arumugam", "https://www.instagram.com/arvindwasfoundhere/"],
    }
    return render_template('index.html',
        projects=projects, skills=skills, certs=certs,
        books=books, timeline=timeline, collaborators=collaborators,
        roles=roles, person=person
    )


@app.route('/project/<slug>')
def project_detail(slug):
    project = next((p for p in projects if p['slug'] == slug), None)
    if not project:
        abort(404)
    next_project = projects[(projects.index(project) + 1) % len(projects)]
    return render_template('project.html', project=project, all_projects=projects, next_project=next_project)


@app.route('/skill/<slug>')
def skill_detail(slug):
    skill = next((s for s in skills if s['slug'] == slug), None)
    if not skill:
        abort(404)
    # Find projects that use this skill
    used_projects = [p for p in projects if p['slug'] in skill['used_in']]
    return render_template('skill.html', skill=skill, used_projects=used_projects, all_skills=skills)


@app.route('/sitemap.xml')
def sitemap():
    paths = ["/"] + [f"/project/{p['slug']}" for p in projects] + [f"/skill/{s['slug']}" for s in skills]
    urls = "".join(f"  <url><loc>{SITE_URL}{path}</loc></url>\n" for path in paths)
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    return Response(xml, mimetype="application/xml")


@app.route('/robots.txt')
def robots():
    return Response(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", mimetype="text/plain")


@app.errorhandler(404)
def not_found(error):
    return render_template('404.html', noindex=True), 404


if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 8082))
    app.run(host='0.0.0.0', port=port, debug=False)
