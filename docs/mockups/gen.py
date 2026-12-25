"""Draws the AutoSlot KZ mockups (own design) and saves mockups.png."""
import os
from playwright.sync_api import sync_playwright

CSS = """body{margin:0;padding:16px;background:#fff;font:13px/1.35 Arial,sans-serif;color:#1c2430;display:flex;gap:14px;width:max-content}
.p{width:250px;height:560px;border:2px solid #1f2a44;border-radius:24px;overflow:hidden;display:flex;flex-direction:column}
header{display:flex;justify-content:space-between;padding:12px 14px;background:#1f2a44;color:#fff;font-weight:bold}header span{font-weight:normal;font-size:11px}
.steps{display:flex;gap:4px;padding:10px 14px 0}.steps i{flex:1;height:5px;border-radius:3px;background:#dde1e7}.steps i.a{background:#f26b1d}
main{flex:1;padding:8px 14px;display:flex;flex-direction:column;gap:7px}h3{margin:0;font-size:15px}
.f{border:1px solid #c5ccd6;border-radius:6px;padding:7px 9px}.on{border:2px solid #f26b1d;background:#fff3ea}.off{background:#eef0f3;color:#9aa1ab}
.tabs{display:flex}.tabs div{flex:1;text-align:center;padding:7px;border-bottom:3px solid #dde1e7}.tabs .a{border-color:#f26b1d;font-weight:bold}
.g{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px}.g div{text-align:center}
.b{margin-top:auto;background:#f26b1d;color:#fff;border-radius:6px;text-align:center;padding:10px;font-weight:bold}small{color:#5c6673}
nav{display:flex;justify-content:space-around;border-top:1px solid #dde1e7;padding:9px 0;font-size:11px;color:#5c6673}nav b{color:#f26b1d}"""

MAP = """<svg viewBox="0 0 220 130" style="border-radius:6px;background:#eef2e6">
<path d="M0 90L220 60M40 0L90 130M140 0L150 130M0 35L220 25" stroke="#fff" stroke-width="7" fill="none"/>
<g fill="#f26b1d" stroke="#fff" stroke-width="3"><circle cx="66" cy="62" r="9"/><circle cx="145" cy="42" r="7"/><circle cx="175" cy="95" r="7"/></g></svg>"""

NAV = "<nav><b>Booking</b><span>My visits</span><span>Call</span><span>Login</span></nav>"


def phone(step, title, body, button, nav=NAV):
    bars = "".join(f'<i class="{"a" if i < step else ""}"></i>' for i in range(4))
    steps = f'<div class="steps">{bars}</div>' if step else ""
    return (f'<div class="p"><header>AutoSlot KZ<span>Astana ▾</span></header>{steps}'
            f'<main><h3>{title}</h3>{body}<div class="b">{button}</div></main>{nav}</div>')


screens = [
    phone(1, "1. Service and center",
          '<div class="tabs"><div class="a">Tire service</div><div>Car wash</div></div>'
          '<small>Service</small><div class="f">Tire fitting ▾</div><small>Service center</small>'
          '<div class="f">Center A, demo address ▾</div>' + MAP, "Next"),
    phone(2, "2. Your car",
          '<small>Car class</small><div class="g"><div class="f on">Small</div><div class="f">Medium</div><div class="f">SUV</div></div>'
          '<small>Wheel size</small><div class="g" style="grid-template-columns:repeat(5,1fr)">' + "".join(
              f'<div class="f{" on" if n == 14 else ""}" style="padding:6px 0">R{n}</div>' for n in range(13, 22)) + '<div class="f" style="padding:6px 0">R22</div></div>'
          '<small>Plate number</small><div class="f">123ABC01</div>'
          '<div class="f">☐ Also store my tires</div>'
          '<div class="f">Job time: <b>40 min</b><br>Price (example): <b>8 000 ₸</b></div>', "Next"),
    phone(3, "3. Date and time",
          '<div class="g"><div class="f">Fri 9</div><div class="f on">Sat 10</div><div class="f">Sun 11</div></div>'
          '<small>Free times, 10 April</small><div class="g"><div class="f">09:00</div><div class="f off">09:40</div>'
          '<div class="f on">10:40</div><div class="f">11:20</div><div class="f">12:00</div><div class="f off">13:00</div></div>',
          "Hold this time"),
    phone(4, "4. Contacts and deposit",
          '<div class="f on">Held for you: <b>09:42</b></div><small>Name</small><div class="f">Demo User</div>'
          '<small>Phone</small><div class="f">+7 700 000 00 00</div>'
          '<div class="f">Center A · Tire fitting<br>10 April, 10:40<br>Price (example): 8 000 ₸<br>Deposit 20%: <b>1 600 ₸</b></div>'
          '<small>Free cancel until 08:40.</small>', "Pay 1 600 ₸"),
    phone(0, "Admin: day schedule",
          '<small>Center A · 10 April · Bay 1</small><div class="f">09:00 123ABC01 · R14 · Confirmed</div>'
          '<div class="f off">10:00 Blocked: lift repair</div><div class="f on">10:40 456DEF01 · R18 · Held</div>'
          '<div class="f">11:40 free</div><div class="f">12:30 789GHI01 · Arrived</div><div class="f">Block time</div>',
          "Add walk-in", ""),
]

here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "mockups.html"), "w") as fh:
    fh.write(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>' + "".join(screens))
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 800, "height": 600}, device_scale_factor=2)
    page.goto("file://" + os.path.join(here, "mockups.html"))
    page.screenshot(path=os.path.join(here, "mockups.png"), full_page=True)
    browser.close()
