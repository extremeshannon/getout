"""The one place for Get Out Aviation's contact details, pricing wording and aircraft list.

Edit this file, then run:  python site/build.py   (rebuilds every page)
"""

# PLACEHOLDER — Shannon to confirm. He sent "907.202.534" (a digit is missing);
# the old getoutaviation.com page used 907.202.5634. Set PHONE = "" to hide the phone everywhere.
PHONE = "(907) 202-5634"
PHONE_TEL = "+19072025634"

EMAIL = "shannon@getoutaviation.com"
LOCATION = "Wasilla, Alaska"
HOURS = ["Mon – Sun", "By Appointment"]

# Pricing is not set yet: this text shows on the Pricing page and the service pages.
PRICING_HEADLINE = "Call for pricing"
PRICING_TEXT = ("Every job is different: aircraft, crew, location and schedule all change the price. "
                "Tell us what you need and we'll send a quote.")

# Staff sign-in for the GOA aircraft records (SkyForge accounts: admin and chief pilot).
LOGIN_URL = "/goa/login"

SITE_URL = "https://getoutaviation.com"

# Aircraft that belong to Get Out Aviation. Live details come from the GOA records
# (/api/goa/public/aircraft); these are the build-time copy used when the page first loads.
AIRCRAFT = [
    {"id": 1, "tail": "N4794F", "year": 1967, "make": "Cessna", "model": "P206B", "engine": "IO-520-A12",
     "jump_plane": True, "photo": "/api/goa/public/aircraft/1/photo"},
    {"id": 4, "tail": "N1372V", "year": 1974, "make": "Cessna", "model": "U206F", "engine": "IO-520-F · 300 hp",
     "jump_plane": True, "photo": "/api/goa/public/aircraft/4/photo"},
    {"id": 2, "tail": "N18067", "year": 1972, "make": "Cessna", "model": "150L", "engine": "",
     "jump_plane": False, "photo": "/api/goa/public/aircraft/2/photo"},
]
