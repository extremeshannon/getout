"""Builds the getoutaviation.com pages (plain HTML) from config.py and the page bodies below.

    python site/build.py

Writes index.html, about.html, ... and aircraft/<tail>.html at the repo root (served by docker/nginx).
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402

V = "1"  # bump to refresh cached css/js
E = html.escape

# ------------------------------------------------------------------ icons (inline SVG, stroke = currentColor)
_I = {
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    "cal": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "down": '<path d="m6 9 6 6 6-6"/>',
    "right": '<path d="m9 18 6-6-6-6"/>',
    "arrow": '<path d="M5 12h14M13 5l7 7-7 7"/>',
    "plane": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
    "chute": '<path d="M3 11a9 9 0 0 1 18 0"/><path d="M3 11c1.5-1.3 3-1.3 4.5 0 1.5-1.3 3-1.3 4.5 0 1.5-1.3 3-1.3 4.5 0 1.5-1.3 3-1.3 4.5 0"/><path d="m3 11 8 8M21 11l-8 8M7.5 11 11 19M16.5 11 13 19"/><rect x="10.5" y="18.5" width="3" height="3" rx="1"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 0 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 0 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 0 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 0 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
    "mtn": '<path d="m2 20 7-12 4 6 2-3 7 9z"/><path d="m7.5 10.5 1.5 1.5 1.5-1.5"/>',
    "team": '<circle cx="9" cy="8" r="3.5"/><path d="M2 21a7 7 0 0 1 14 0"/><circle cx="17.5" cy="9" r="2.5"/><path d="M17 14.2a5 5 0 0 1 5 5.3"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "cap": '<path d="M3 13c0-4 4-7 9-7s9 3 9 7H3z"/><path d="M5 13v2a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-2"/><path d="M12 8.5v2"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "close": '<path d="M18 6 6 18M6 6l12 12"/>',
    "book": '<path d="M2 4h7a3 3 0 0 1 3 3v14a2 2 0 0 0-2-2H2z"/><path d="M22 4h-7a3 3 0 0 0-3 3v14a2 2 0 0 1 2-2h8z"/>',
    "photo": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-5-5L5 21"/>',
    "tag": '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8z"/><circle cx="7" cy="7" r="1.5"/>',
    "star": '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/>',
}


def icon(name: str, cls: str = "i") -> str:
    fill = ' fill="currentColor" stroke="none"' if name == "star" else ""
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{fill}>{_I[name]}</svg>')


STAR = icon("star", "i star")

SERVICES = [
    ("jump-ship-operations", "Jump Ship Operations", "chute", "card-jumpship.jpg",
     "Professional, mission-focused jump ship operations for sport skydiving, training and special events."),
    ("jump-plane-training", "Jump Plane Training", "plane", "card-training.jpg",
     "Comprehensive training to become a skilled, jump plane-ready pilot, with real-world Alaska operating experience."),
    ("custom-aviation-solutions", "Custom Aviation Solutions", "gear", "card-custom.jpg",
     "Flexible aviation support for drop zones, teams, events and special missions across Alaska."),
]


def slug(tail: str) -> str:
    return tail.lower()


# ------------------------------------------------------------------ layout
def nav(active: str) -> str:
    def li(key, label, href, sub=None):
        on = ' class="on"' if key == active else ""
        if not sub:
            return f'<li><a href="{href}"{on}>{label}</a></li>'
        items = "".join(f'<li><a href="{h}">{E(t)}</a></li>' for t, h in sub)
        return (f'<li class="dd"><a href="{href}"{on} aria-haspopup="true">{label}{icon("down", "i caret")}</a>'
                f'<button type="button" class="dd-open" aria-label="Show {label} pages">{icon("down")}</button>'
                f'<ul class="dd-menu">{items}</ul></li>')
    svc = [("All Services", "/services")] + [(t, f"/{s}") for s, t, *_ in SERVICES]
    ac = [("All Aircraft", "/aircraft")] + [(f'{a["tail"]} · {a["make"]} {a["model"]}', f'/aircraft/{slug(a["tail"])}') for a in C.AIRCRAFT]
    return ('<ul class="nav-list">' + li("home", "Home", "/") + li("about", "About", "/about")
            + li("services", "Services", "/services", svc) + li("aircraft", "Aircraft", "/aircraft", ac)
            + li("pricing", "Pricing", "/pricing") + li("booking", "Booking", "/booking") + li("gallery", "Gallery", "/gallery")
            + li("contact", "Contact", "/contact")
            + f'<li class="login"><a href="{C.LOGIN_URL}">{icon("user")}Login</a></li></ul>')


def contact_bits(cls: str = "") -> str:
    out = []
    if C.PHONE:
        out.append(f'<a href="tel:{C.PHONE_TEL}">{icon("phone")}<span>{E(C.PHONE)}</span></a>')
    out.append(f'<a href="mailto:{C.EMAIL}">{icon("mail")}<span>{E(C.EMAIL)}</span></a>')
    out.append(f'<span>{icon("pin")}<span>{E(C.LOCATION)}</span></span>')
    return "".join(out)


def header(active: str) -> str:
    return f'''<a class="skip" href="#main">Skip to main content</a>
<header class="hdr">
  <a class="brand" href="/" aria-label="Get Out Aviation home">
    <picture><source srcset="/assets/brand/goa-horizontal.webp" type="image/webp"><img src="/assets/brand/goa-horizontal.png" alt="Get Out Aviation · Freedom to Fly" width="380" height="120"></picture>
  </a>
  <div class="hdr-right">
    <div class="topbar">
      <div class="tb-info">{contact_bits()}</div>
      <a class="btn btn-red btn-sm" href="/booking">{icon("cal")}Book a Flight</a>
    </div>
    <nav class="nav" id="nav" aria-label="Main">{nav(active)}</nav>
  </div>
  <button type="button" class="nav-toggle" aria-controls="nav" aria-expanded="false">{icon("menu", "i open")}{icon("close", "i shut")}<span class="sr">Menu</span></button>
</header>'''


MOUNTAINS = '''<svg class="mtns" viewBox="0 0 1600 90" preserveAspectRatio="none" aria-hidden="true">
<path fill="#0A3161" d="M0 90V62l60-20 45 14 70-34 55 26 48-10 80-34 60 30 40-8 70 26 55-18 80-30 70 32 46-12 64 22 52-16 70-28 62 30 48-6 70 22 60-20 60 16 70-26 64 22 40-4 66 18V90z"/>
<path fill="#e9eef5" d="m175 22 22 11-12 2-10-6-8 6-6-3zm233-14 25 13-14 1-11-7-9 8-8-4zm393-10 24 14-13 0-11-6-9 7-9-3zm297 4 22 12-13 1-9-6-9 6-7-3zm345 0 21 13-12 1-10-6-8 6-8-3z"/>
<path fill="#071526" d="M0 90V76l90-14 70 10 90-24 80 20 70-8 100 18 90-22 80 16 90-10 100 20 80-18 90 12 100-20 80 18 90-8 100 14 80-10 120 10V90z"/>
</svg>'''


def footer() -> str:
    svc = "".join(f'<li><a href="/{s}">{t}</a></li>' for s, t, *_ in SERVICES)
    ac = "".join(f'<li><a href="/aircraft/{slug(a["tail"])}"><span class="mono">{a["tail"]}</span> {a["make"]} {a["model"]}</a></li>' for a in C.AIRCRAFT)
    return f'''<footer class="ftr">
  {MOUNTAINS}
  <div class="strip"><span class="bar"></span>{STAR}<span>Jump Ship Operations</span><i></i><span>Jump Plane Training</span><i></i><span>Custom Aviation Solutions</span>{STAR}<span class="bar"></span></div>
  <div class="ftr-in">
    <div class="ftr-brand"><img src="/assets/brand/goa-wings.png" alt="Get Out Aviation" width="320" height="107" loading="lazy">
      <p>Alaska aviation built for skydivers, by skydivers.</p></div>
    <div><h4>Services</h4><ul>{svc}</ul></div>
    <div><h4>Aircraft</h4><ul>{ac}</ul></div>
    <div><h4>Contact</h4><div class="ftr-contact">{contact_bits()}</div>
      <a class="btn btn-red btn-sm" href="/booking">{icon("cal")}Book a Flight</a></div>
  </div>
  <div class="ftr-base"><span>© <span data-year>2026</span> Get Out Aviation LLC · {E(C.LOCATION)}</span><a href="{C.LOGIN_URL}">{icon("user")}Staff sign-in</a></div>
</footer>'''


def page(path: str, title: str, desc: str, active: str, body: str, extra_head: str = "") -> None:
    canon = C.SITE_URL + ("/" if path == "index" else "/" + path)
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{C.SITE_URL}/assets/brand/goa-primary.png"><meta property="og:type" content="website">
<meta name="theme-color" content="#071526">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;1,700;1,800&family=IBM+Plex+Mono:wght@500;600&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/styles.css?v={V}">
{extra_head}</head>
<body>
{header(active)}
<main id="main">
{body}
</main>
{footer()}
<script src="/main.js?v={V}" defer></script>
</body>
</html>
'''
    out = ROOT / (path + ".html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8", newline="\n")


# ------------------------------------------------------------------ blocks
def hero(img: str, eyebrow: str, h1: str, ribbon: str, text: str, buttons: str = "", cls: str = "") -> str:
    eb = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    rb = f'<p class="ribbon">{STAR}<span>{ribbon}</span>{STAR}</p>' if ribbon else ""
    return f'''<section class="hero {cls}" style="--hero:url('/assets/img/{img}')">
  <div class="hero-in">
    {eb}<h1 class="chrome">{h1}</h1>{rb}
    <p class="lead">{text}</p>
    {f'<div class="btns">{buttons}</div>' if buttons else ''}
  </div>
</section>'''


def svc_cards() -> str:
    cards = "".join(f'''<a class="svc-card" href="/{s}" style="--img:url('/assets/img/{img}')">
      {icon(ic, "i big")}<h3>{t}</h3><span class="go">{icon("right")}</span></a>''' for s, t, ic, img, _ in SERVICES)
    return f'<section class="svc-cards wrap">{cards}</section>'


def ac_card(a: dict) -> str:
    role = "Jump Ship / Utility" if a["jump_plane"] else "Training / Utility"
    eng = f'<li>{icon("gear")}<span data-f="engine">{E(a["engine"])}</span></li>' if a["engine"] else ""
    return f'''<article class="ac-card" data-ac="{a["id"]}">
  <a class="ac-photo" href="/aircraft/{slug(a["tail"])}"><img src="{a["photo"]}" alt="{a["tail"]}, {a["year"]} {a["make"]} {a["model"]}" loading="lazy" width="640" height="400">
    <span class="ac-tag"><b class="mono">{a["tail"]}</b><span data-f="mm">{a["make"]} {a["model"]}</span></span></a>
  <ul class="ac-facts">
    <li>{icon("plane")}<span data-f="ymm">{a["year"]} {a["make"]} {a["model"]}</span></li>{eng}
    <li>{icon("team")}<span data-f="role">{role}</span></li>
    <li>{icon("mtn")}<span>Alaska Operations</span></li>
  </ul>
  <a class="btn btn-outline btn-sm" href="/aircraft/{slug(a["tail"])}">View Details{icon("right")}</a>
</article>'''


def weather_card() -> str:
    return f'''<aside class="wx" data-weather>
  <div class="wx-h">{icon("pin")}<span>Wasilla, Alaska</span><small class="mono">PAWS</small></div>
  <div class="wx-b">
    <div class="wx-t"><b data-w="temp">--°F</b><span data-w="sky">Loading weather…</span></div>
    <ul class="wx-l"><li>Wind: <span data-w="wind">--</span></li><li>Vis: <span data-w="vis">--</span></li><li>Alt: <span data-w="alt">--</span></li></ul>
  </div>
  <p class="wx-f"><span data-w="obs"></span> · <a href="https://aviationweather.gov/data/metar/?id=PAWS&amp;hours=0&amp;decoded=yes" rel="noopener" target="_blank">METAR</a></p>
</aside>'''


def book_form(title: str = "Book a Flight") -> str:
    opts = "".join(f'<option>{t}</option>' for _, t, *_ in SERVICES) + "<option>Other</option>"
    return f'''<form class="book" action="/api/goa/public/book" method="post" data-book>
  <h2>{icon("cal")}{title}</h2>
  <label><span>Name</span><input name="name" autocomplete="name" required maxlength="160"></label>
  <label><span>Email</span><input name="email" type="email" autocomplete="email" required maxlength="320"></label>
  <label><span>Phone</span><input name="phone" type="tel" autocomplete="tel" maxlength="40"></label>
  <label><span>Service</span><select name="service" required><option value="">Service (Jump Ship, Training, Other)</option>{opts}</select></label>
  <label><span>Preferred date</span><input name="preferred_date" type="date"></label>
  <label class="full"><span>Message</span><textarea name="message" rows="4" maxlength="4000" placeholder="Tell us about the flight, group size, dates or questions."></textarea></label>
  <label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
  <input type="hidden" name="ft" value="">
  <button class="btn btn-red" type="submit">Request Booking{icon("right")}</button>
  <p class="form-msg" role="status" aria-live="polite"></p>
</form>'''


def contact_list() -> str:
    rows = []
    if C.PHONE:
        rows.append(f'<li>{icon("phone")}<a href="tel:{C.PHONE_TEL}">{E(C.PHONE)}</a></li>')
    rows.append(f'<li>{icon("mail")}<a href="mailto:{C.EMAIL}">{E(C.EMAIL)}</a></li>')
    rows.append(f'<li>{icon("pin")}<span>{E(C.LOCATION)}</span></li>')
    rows.append(f'<li>{icon("clock")}<span>{"<br>".join(E(h) for h in C.HOURS)}</span></li>')
    return f'<ul class="contact-list">{"".join(rows)}</ul>'


def h2(t: str) -> str:
    return f'<h2 class="sec-h"><i></i>{t}</h2>'


def features(items) -> str:
    return '<div class="feats">' + "".join(f'<div class="feat">{icon(ic, "i big")}<div><h3>{t}</h3><p>{d}</p></div></div>' for ic, t, d in items) + "</div>"


def tiles(items) -> str:
    return '<div class="tiles">' + "".join(f'<a class="tile" href="{h}">{icon(ic, "i big")}<span>{t}</span>{icon("right", "i go")}</a>' for ic, t, h in items) + "</div>"


def cta(text: str = "Ready to fly?") -> str:
    ph = f'<a class="btn btn-ghost" href="tel:{C.PHONE_TEL}">{icon("phone")}{E(C.PHONE)}</a>' if C.PHONE else ""
    return f'''<section class="cta"><div class="wrap"><h2 class="chrome sm">{text}</h2>
  <p>Jump ship support, pilot training or something custom: tell us what you need.</p>
  <div class="btns"><a class="btn btn-red" href="/booking">{icon("cal")}Book a Flight</a>{ph}<a class="btn btn-ghost" href="mailto:{C.EMAIL}">{icon("mail")}Email us</a></div></div></section>'''


BTN_BOOK = f'<a class="btn btn-red" href="/booking">{icon("plane")}Book a Flight</a>'
BTN_AC = f'<a class="btn btn-ghost" href="/aircraft">{icon("plane")}Our Aircraft</a>'

# ------------------------------------------------------------------ pages
def build() -> None:
    ac_json = json.dumps([{k: a[k] for k in ("id", "tail")} for a in C.AIRCRAFT])
    jump = [a for a in C.AIRCRAFT if a["jump_plane"]]

    # Home
    page("index", "Get Out Aviation | Jump Ship Operations & Jump Plane Training · Wasilla, Alaska",
         "Get Out Aviation provides jump ship operations, jump plane training and custom aviation solutions from Wasilla, Alaska.",
         "home", hero("hero-n4794f.jpg", "Alaska Aviation Operations", "Get Out<br>Aviation", "Freedom to Fly.",
                      "Aviation services based in Alaska, specializing in jump ship operations, jump plane training, and customized aviation solutions.",
                      BTN_BOOK + BTN_AC, "hero-home")
         + svc_cards()
         + f'''<section class="home-row wrap">
  <div class="home-ac">{h2("Our Aircraft")}<p class="kicker">Reliable · Versatile · Alaska Ready</p>
    <div class="ac-grid two">{"".join(ac_card(a) for a in jump)}</div></div>
  <div class="home-about">{h2("About Get Out Aviation")}
    <p>Get Out Aviation (GOA) provides safe, professional aviation operations in Alaska, with a focus on jump ship operations, jump plane training, and customized aviation solutions.</p>
    <a class="btn btn-red btn-sm" href="/about">Learn More{icon("right")}</a>
    {weather_card()}</div>
</section>''' + cta())

    # About
    page("about", "About Get Out Aviation | Alaska Aviation Built for Skydivers",
         "Get Out Aviation is an Alaska-based aviation operation focused on jump ship operations and jump plane pilot training.",
         "about", hero("about-n4794f.jpg", "", "About<br>Get Out Aviation", "Jump Ship Operations",
                       "Alaska-based aviation built for skydivers, by <b>skydivers.</b>", BTN_BOOK)
         + f'''<section class="wrap about-grid">
  <img class="rounded" src="/assets/img/sunset-exit.jpg" alt="Skydiver exiting a jump plane at sunset" width="487" height="210" loading="lazy">
  <div>{h2("Our Story")}
    <p>Get Out Aviation (GOA) is an Alaska-based aviation operation focused on jump ship operations and jump plane pilot training. Built from a passion for aviation, skydiving, and Alaska's unique flying environment, GOA provides safe, reliable aircraft and professional training to support the skydiving community.</p>
    <p>Based in Wasilla, Alaska, we combine experience, Alaskan operational knowledge, and a mission-focused approach to serve the skydiving and aviation community.</p></div>
  <div class="mission">{h2("Our Mission")}<ul>
    <li>{icon("target", "i big")}<span>Provide safe, reliable jump ship operations.</span></li>
    <li>{icon("cap", "i big")}<span>Train skilled, mission-ready jump plane pilots.</span></li>
    <li>{icon("mtn", "i big")}<span>Support and grow Alaska's skydiving community.</span></li></ul></div>
</section>
<section class="wrap">{tiles([("chute", "Jump Ship Operations", "/jump-ship-operations"), ("plane", "Jump Plane Training", "/jump-plane-training"), ("team", "Experienced Team", "/about#team"), ("mtn", "Alaska Operations", "/custom-aviation-solutions")])}</section>
<section class="wrap" id="team">{features([("mtn", "Alaska Operations", "Built for Alaska conditions and remote operations."), ("chute", "Jump Expertise", "Dedicated to jump ship operations and training."), ("team", "Mission Focused", "Safe, reliable and customer driven.")])}</section>''' + cta())

    # Services
    svc_big = "".join(f'''<article class="svc-big" style="--img:url('/assets/img/{img}')">
  <div class="svc-img"><img src="/assets/img/{img2}" alt="" loading="lazy"></div>
  <div class="svc-txt">{icon(ic, "i big")}<h2>{t}</h2><p>{d}</p><a class="btn btn-red btn-sm" href="/{s}">Learn More{icon("right")}</a></div>
</article>''' for (s, t, ic, img, d), img2 in zip(SERVICES, ["sunset-exit.jpg", "cockpit.jpg", "alaska-lake.jpg"]))
    page("services", "Services | Get Out Aviation",
         "Jump ship operations, jump plane training and custom aviation solutions in Alaska.",
         "services", hero("hero-n4794f.jpg", "", "Our Services", "Jump Ship Operations &amp; Jump Plane Training",
                          "Specialized aviation services for skydiving operations, pilot training, and Alaska's unique flying environment.", BTN_BOOK)
         + f'<section class="wrap svc-list">{svc_big}</section><section class="wrap">'
         + features([("mtn", "Alaska Experience", "Training and operations in a real Alaska environment."),
                     ("team", "Experienced Team", "Professional pilots with skydiving operations experience."),
                     ("shield", "Safety Focused", "A strong commitment to safe, reliable operations."),
                     ("gear", "Custom Solutions", "Flexible support for drop zones, teams and special missions.")]) + "</section>" + cta())

    checks = lambda items: '<ul class="checks">' + "".join(f"<li>{icon('check')}<span>{i}</span></li>" for i in items) + "</ul>"
    price_note = f'<div class="price-note">{icon("tag", "i big")}<div><h3>{E(C.PRICING_HEADLINE)}</h3><p>{E(C.PRICING_TEXT)}</p></div><a class="btn btn-red btn-sm" href="/booking">Request a Quote{icon("right")}</a></div>'

    page("jump-ship-operations", "Jump Ship Operations | Get Out Aviation",
         "Reliable, experienced jump ship operations for skydiving, training, events and organized groups throughout Alaska.",
         "services", hero("jumpship-door.jpg", "", "Jump Ship<br>Operations", "Alaska Skydiving Support",
                          "Reliable, experienced jump ship operations for skydiving, training, events and organized groups throughout Alaska.", BTN_BOOK + BTN_AC, "hero-photo")
         + f'''<section class="wrap pills-row">{checks(["Reliable Aircraft", "Experienced Crew", "Alaska Proven", "Flexible Operations"])}</section>
<section class="wrap split">
  <div>{h2("What We Provide")}
    <p>Professional, mission-focused jump ship operations for sport skydiving, training and special events. Our Cessna 206 jump ships are flown by pilots with skydiving operations experience and maintained to a strict schedule.</p>
    {checks(["Jump ship and pilot for drop zones, boogies and events", "Sport, student and tandem loads", "Demo and special-event jumps (with the required approvals)", "Organized groups and team training camps"])}</div>
  <img class="rounded" src="/assets/img/sunset-exit.jpg" alt="Skydiver exiting at sunset" loading="lazy">
</section>
<section class="wrap">{h2("Jump Ships")}<div class="ac-grid two">{"".join(ac_card(a) for a in jump)}</div></section>
<section class="wrap">{price_note}</section>''' + cta())

    page("jump-plane-training", "Jump Plane Training | Get Out Aviation",
         "Aircraft familiarization, jump run procedures, exit coordination and operational training for jump pilots and jump crews.",
         "services", hero("training-door.jpg", "", "Jump Plane<br>Training", "Skydiving Aircraft Training",
                          "Aircraft familiarization, jump run procedures, exit coordination and operational training for skydivers and jump crews.", BTN_BOOK, "hero-photo")
         + f'''<section class="wrap split">
  <div>{h2("What You'll Learn")}
    {checks(["<b>Jump Run Planning</b> · winds, spotting, separation and airspace", "<b>Aircraft &amp; Door Operations</b> · configuration, weight and balance, door and step", "<b>Exit Procedures &amp; Safety</b> · climb-out, exits, emergencies and go-arounds", "<b>Crew Coordination</b> · working with jumpmasters, manifest and the drop zone"])}
    <p>Comprehensive training to become a skilled, jump plane-ready pilot, with real-world Alaska operating experience.</p></div>
  <img class="rounded" src="/assets/img/cockpit.jpg" alt="Pilot at the controls of a jump plane" loading="lazy">
</section>
<section class="wrap">{features([("plane", "Real Jump Aircraft", "Train in the Cessna 206s we fly jumpers in."), ("mtn", "Alaska Conditions", "Mountains, weather and short days, flown for real."), ("shield", "Safety First", "Procedures, emergencies and decision making."), ("team", "Crew Focus", "Pilots, jumpmasters and ground crew working as one.")])}</section>
<section class="wrap">{price_note}</section>''' + cta("Ready to train?"))

    page("custom-aviation-solutions", "Custom Aviation Solutions | Get Out Aviation",
         "Flexible aviation support for drop zones, teams, events and special missions in Alaska.",
         "services", hero("about-n4794f.jpg", "", "Custom Aviation<br>Solutions", "Built Around Your Mission",
                          "Flexible support for drop zones, teams and special missions, with Alaska experience and the aircraft to match.", BTN_BOOK)
         + f'''<section class="wrap split">
  <div>{h2("How We Can Help")}
    {checks(["Aircraft and pilot support for drop zones and events", "Team camps, record attempts and organized jumps", "Aircraft familiarization and operations consulting", "Special missions: tell us what you need"])}
    <p>Every operation is different. Tell us about the mission, the dates and the location, and we'll put together a plan and a quote.</p></div>
  <img class="rounded" src="/assets/img/alaska-lake.jpg" alt="Alaska mountains and lake" loading="lazy">
</section>
<section class="wrap">{price_note}</section>''' + cta())

    # Aircraft list + one page per plane
    page("aircraft", "Our Aircraft | Get Out Aviation",
         "Get Out Aviation's aircraft: Cessna 206 jump ships and more, based in Wasilla, Alaska.",
         "aircraft", f'''<section class="page-h" style="--hero:url('/assets/img/alaska-lake.jpg')"><div class="wrap"><h1 class="chrome">Our Aircraft</h1><p class="kicker light">Rugged · Reliable · Alaska Ready</p></div></section>
<section class="wrap"><div class="ac-grid">{"".join(ac_card(a) for a in C.AIRCRAFT)}</div></section>''' + cta(),
         f'<script>window.GOA_AC={ac_json}</script>\n')
    for a in C.AIRCRAFT:
        role = "Jump Ship / Utility" if a["jump_plane"] else "Training / Utility"
        rows = [("Registration", f'<span class="mono">{a["tail"]}</span>', "tail"), ("Year", a["year"], "year"),
                ("Make / Model", f'{a["make"]} {a["model"]}', "mm"), ("Engine", a["engine"] or "—", "engine"),
                ("Role", role, "role"), ("Status", "In service", "status")]
        tbl = "".join(f'<tr><th>{k}</th><td data-f="{f}">{v}</td></tr>' for k, v, f in rows)
        page(f"aircraft/{slug(a['tail'])}", f"{a['tail']} · {a['year']} {a['make']} {a['model']} | Get Out Aviation",
             f"{a['tail']}, a {a['year']} {a['make']} {a['model']} flown by Get Out Aviation in Alaska.",
             "aircraft", f'''<section class="page-h" style="--hero:url('/assets/img/alaska-lake.jpg')"><div class="wrap"><p class="eyebrow">Our Aircraft</p><h1 class="chrome"><span class="mono-h">{a["tail"]}</span></h1><p class="kicker light">{a["year"]} {a["make"]} {a["model"]}</p></div></section>
<section class="wrap ac-detail" data-ac="{a["id"]}">
  <img class="rounded ac-big" src="{a["photo"]}" alt="{a["tail"]}, {a["year"]} {a["make"]} {a["model"]}" width="1200" height="750">
  <div>{h2("Specifications")}<table class="spec">{tbl}</table>
    <p>{"One of our jump ships: flown for skydiving operations and jump plane training across Alaska." if a["jump_plane"] else "Part of the Get Out Aviation fleet in Alaska."}</p>
    <div class="btns">{BTN_BOOK}<a class="btn btn-outline" href="/aircraft">All Aircraft{icon("right")}</a></div></div>
</section>''' + cta(), f'<script>window.GOA_AC={ac_json}</script>\n')

    page("pricing", "Pricing | Get Out Aviation", "Pricing for jump ship operations, jump plane training and custom aviation work: request a quote.",
         "pricing", f'''<section class="page-h" style="--hero:url('/assets/img/alaska-lake.jpg')"><div class="wrap"><h1 class="chrome">Pricing</h1><p class="kicker light">Quotes built around your mission</p></div></section>
<section class="wrap">{price_note}</section>
<section class="wrap price-grid">''' + "".join(f'''<article class="price-card">{icon(ic, "i big")}<h3>{t}</h3><p>{d}</p><p class="price">{E(C.PRICING_HEADLINE)}</p><a class="btn btn-outline btn-sm" href="/booking">Request a Quote{icon("right")}</a></article>''' for s, t, ic, _, d in SERVICES) + "</section>" + cta())

    page("booking", "Book a Flight | Get Out Aviation", "Request a booking with Get Out Aviation: jump ship operations, jump plane training or custom work.",
         "booking", f'''<section class="page-h" style="--hero:url('/assets/img/alaska-lake.jpg')"><div class="wrap"><h1 class="chrome">Book a Flight</h1><p class="kicker light">Tell us what you need · we'll confirm by email</p></div></section>
<section class="wrap contact-grid"><div>{h2("How Booking Works")}
  {'<ol class="steps"><li>Send the request with the service and the date you want.</li><li>We check aircraft, pilot and weather and reply with a plan and a quote.</li><li>Once you confirm, the flight is on the schedule.</li></ol>'}
  {contact_list()}</div>{book_form()}</section>''')

    gal = "".join(f'<figure><img src="{a["photo"]}" alt="{a["tail"]}, {a["year"]} {a["make"]} {a["model"]}" loading="lazy"><figcaption><span class="mono">{a["tail"]}</span> {a["make"]} {a["model"]}</figcaption></figure>' for a in C.AIRCRAFT)
    gal += "".join(f'<figure><img src="/assets/img/{f}" alt="{t}" loading="lazy"><figcaption>{t}</figcaption></figure>' for f, t in [("sunset-exit.jpg", "Sunset exit"), ("training-door.jpg", "Jump run"), ("jumpship-door.jpg", "Out the door"), ("alaska-lake.jpg", "Alaska")])
    page("gallery", "Gallery | Get Out Aviation", "Photos of Get Out Aviation's aircraft and operations in Alaska.",
         "gallery", f'''<section class="page-h" style="--hero:url('/assets/img/alaska-lake.jpg')"><div class="wrap"><h1 class="chrome">Gallery</h1><p class="kicker light">Aircraft · Skydiving · Alaska</p></div></section>
<section class="wrap gallery">{gal}</section>''' + cta())

    page("contact", "Contact Get Out Aviation | Wasilla, Alaska", "Questions, quotes or bookings: contact Get Out Aviation in Wasilla, Alaska.",
         "contact", f'''<section class="page-h" style="--hero:url('/assets/img/alaska-lake.jpg')"><div class="wrap"><h1 class="chrome">Contact Get Out Aviation</h1></div></section>
<section class="wrap contact-grid"><div><p class="lead dark">Have a question, need a quote, or ready to book a flight? Get in touch with us — we're here to help.</p>
  {contact_list()}{weather_card()}</div>{book_form()}</section>''')

    page("404", "Page not found | Get Out Aviation", "That page isn't here.", "",
         f'<section class="page-h" style="--hero:url(\'/assets/img/alaska-lake.jpg\')"><div class="wrap"><h1 class="chrome">Off course</h1><p class="kicker light">That page isn\'t here.</p></div></section><section class="wrap"><div class="btns"><a class="btn btn-red" href="/">Home{icon("right")}</a><a class="btn btn-outline" href="/contact">Contact{icon("right")}</a></div></section>')

    (ROOT / "site.webmanifest").write_text(json.dumps({
        "name": "Get Out Aviation", "short_name": "GOA", "start_url": "/", "display": "standalone",
        "background_color": "#071526", "theme_color": "#071526",
        "icons": [{"src": "/assets/brand/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/assets/brand/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1), encoding="utf-8")
    print("built")


if __name__ == "__main__":
    build()
