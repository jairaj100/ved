#@title Vedic Astrology Calculator {display-mode: "form"}
import sys, subprocess, warnings
warnings.filterwarnings("ignore")

try:
    import swisseph as swe
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "pyswisseph"])
    import swisseph as swe

from datetime import datetime, timedelta, timezone
import ipywidgets as widgets
from IPython.display import HTML, display
from google.colab import output

IST = timezone(timedelta(hours=5, minutes=30))

ALLOWED_DIV_CHARTS = {
    "D2", "D3", "D4", "D7", "D10", "D12",
    "D16", "D20", "D24", "D27", "D30", "D45", "D60"
}

DIV_CHART_TITLES = {
    "D2": "D2 (Hora Chart)",
    "D3": "D3 (Drekkana Chart)",
    "D4": "D4 (Chaturthamsha Chart)",
    "D7": "D7 (Saptamsha Chart)",
    "D10": "D10 (Dashamsha Chart)",
    "D12": "D12 (Dwadashamsha Chart)",
    "D16": "D16 (Shodashamsha Chart)",
    "D20": "D20 (Vimshamsha Chart)",
    "D24": "D24 (Chaturvimshamsha Chart)",
    "D27": "D27 (Bhamsha / Nakshatramsha Chart)",
    "D30": "D30 (Trimshamsha Chart)",
    "D45": "D45 (Khavedamsha Chart)",
    "D60": "D60 (Shashtiamsha Chart)",
}

HOUSE_MEANINGS = {
    1: "Self/identity boost",
    2: "Wealth/family boost",
    3: "Effort/courage/media",
    4: "Home/comfort/property",
    5: "Creativity/intellect/gains",
    6: "Service/debt/health check",
    7: "Partnerships/public focus",
    8: "Transformation/research/depth",
    9: "Dharma/luck/higher learning",
    10: "Career/authority/status",
    11: "Income/networks/fulfillment",
    12: "Rest/foreign/release",
}

HOUSE_BASE_SCORE = {
    1: 9.0, 5: 9.0, 9: 9.0,
    4: 7.0, 7: 7.0, 10: 7.0,
    3: 6.0, 11: 6.0,
    2: 5.0,
    6: -3.0,
    8: -7.0, 12: -7.0,
}

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
}
MONTH_NAMES_3L = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

SIGNS_SANSKRIT = [
    "Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
    "Tula", "Vrishchika", "Dhanu", "Makara", "Kumbha", "Meena"
]
SIGNS_ENGLISH = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]
SIGNS_3L = ["ARI", "TAU", "GEM", "CAN", "LEO", "VIR", "LIB", "SCO", "SAG", "CAP", "AQU", "PIS"]
SIGN_LORDS_3L = ["MAR", "VEN", "MER", "MON", "SUN", "MER", "VEN", "MAR", "JUP", "SAT", "SAT", "JUP"]

PLANET_FULL_NAME = {
    "ASC": "ASC (Lagna)", "SUN": "Sun", "MON": "Moon", "MAR": "Mars", "MER": "Mercury",
    "JUP": "Jupiter", "VEN": "Venus", "SAT": "Saturn", "RAH": "Rahu", "KET": "Ketu"
}

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]
STAR_LORDS_3L = [
    "KET", "VEN", "SUN", "MON", "MAR", "RAH", "JUP", "SAT", "MER",
    "KET", "VEN", "SUN", "MON", "MAR", "RAH", "JUP", "SAT", "MER",
    "KET", "VEN", "SUN", "MON", "MAR", "RAH", "JUP", "SAT", "MER"
]

TITHI_NAMES = [
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima"
]

MASAM_BY_NM_SUN_SIGN = [
    "Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada", "Ashwina",
    "Kartika", "Margashirsha", "Pausha", "Magha", "Phalguna", "Chaitra"
]

RITHU_BY_MASAM = {
    "Chaitra": "Vasanta (Spring)", "Vaishakha": "Vasanta (Spring)",
    "Jyeshtha": "Grishma (Summer)", "Ashadha": "Grishma (Summer)",
    "Shravana": "Varsha (Monsoon)", "Bhadrapada": "Varsha (Monsoon)",
    "Ashwina": "Sharad (Autumn)", "Kartika": "Sharad (Autumn)",
    "Margashirsha": "Hemanta (Pre-Winter)", "Pausha": "Hemanta (Pre-Winter)",
    "Magha": "Shishira (Winter)", "Phalguna": "Shishira (Winter)",
}

DASHA_ORDER = ["KET", "VEN", "SUN", "MON", "MAR", "RAH", "JUP", "SAT", "MER"]
DASHA_YEARS = {
    "KET": 7.0, "VEN": 20.0, "SUN": 6.0, "MON": 10.0, "MAR": 7.0,
    "RAH": 18.0, "JUP": 16.0, "SAT": 19.0, "MER": 17.0
}

ASPECT_OFFSETS = {
    "ASC": [7], "SUN": [7], "MON": [7], "MAR": [4, 7, 8], "MER": [7],
    "JUP": [5, 7, 9], "VEN": [7], "SAT": [3, 7, 10], "RAH": [5, 7, 9], "KET": [5, 7, 9]
}

OWN_SIGNS = {
    "SUN": {4}, "MON": {3}, "MAR": {0, 7}, "MER": {2, 5},
    "JUP": {8, 11}, "VEN": {1, 6}, "SAT": {9, 10}, "RAH": {10}, "KET": {7}
}
EXALTATION_SIGN = {"SUN": 0, "MON": 1, "MAR": 9, "MER": 5, "JUP": 3, "VEN": 11, "SAT": 6}
DEBILITATION_SIGN = {"SUN": 6, "MON": 7, "MAR": 3, "MER": 11, "JUP": 9, "VEN": 5, "SAT": 0}
PUSHKARA_NAVAMSA_SIGNS = {
    0: {6, 7}, 1: {1, 2}, 2: {5, 6}, 3: {10, 11},
    4: {6, 7}, 5: {1, 2}, 6: {5, 6}, 7: {10, 11},
    8: {6, 7}, 9: {1, 2}, 10: {5, 6}, 11: {10, 11}
}

NATURAL_FRIENDS = {
    "SUN": {"MON", "MAR", "JUP"},
    "MON": {"SUN", "MER"},
    "MAR": {"SUN", "MON", "JUP"},
    "MER": {"SUN", "VEN"},
    "JUP": {"SUN", "MON", "MAR"},
    "VEN": {"MER", "SAT"},
    "SAT": {"MER", "VEN"},
    "RAH": {"MER", "VEN", "SAT"},
    "KET": {"MAR", "JUP"},
}
NATURAL_ENEMIES = {
    "SUN": {"VEN", "SAT"},
    "MON": set(),
    "MAR": {"MER"},
    "MER": {"MON"},
    "JUP": {"MER", "VEN"},
    "VEN": {"SUN", "MON"},
    "SAT": {"SUN", "MON", "MAR"},
    "RAH": {"SUN", "MON", "MAR"},
    "KET": {"SUN", "MON"},
}

BENEFIC_PLANETS = {"JUP", "VEN", "MER", "MON"}
MALEFIC_PLANETS = {"SAT", "MAR", "RAH", "KET"}

PLANETS = [
    ("SUN", swe.SUN), ("MON", swe.MOON), ("MAR", swe.MARS), ("MER", swe.MERCURY),
    ("JUP", swe.JUPITER), ("VEN", swe.VENUS), ("SAT", swe.SATURN), ("RAH", swe.MEAN_NODE)
]

def fmt_deg_in_sign(deg_360):
    d_sign = deg_360 % 30.0
    d = int(d_sign)
    rem_m = (d_sign - d) * 60.0
    m = int(rem_m)
    s = int(round((rem_m - m) * 60.0))
    if s == 60: s = 0; m += 1
    if m == 60: m = 0; d += 1
    return f"{d:02d}°{m:02d}'{s:02d}\""

def fmt_dd_mmm_yy(dt_obj):
    return f"{dt_obj.day:02d}-{MONTH_NAMES_3L[dt_obj.month - 1]}-{dt_obj.year % 100:02d}"

def fmt_hh_mm_ss(dt_obj):
    return f"{dt_obj.hour:02d}:{dt_obj.minute:02d}:{dt_obj.second:02d}"

def fmt_title_case_3l(code_3l):
    return code_3l.capitalize()

def get_dasha_status(start_dt, end_dt, ref_dt):
    if ref_dt >= end_dt: return "Completed"
    if start_dt <= ref_dt < end_dt: return "Running"
    return "Pending"

def get_house_num(sign_idx, asc_sign_idx):
    return ((sign_idx - asc_sign_idx) % 12) + 1

def get_house_label(sign_idx, asc_sign_idx):
    return f"{get_house_num(sign_idx, asc_sign_idx)}H"

def get_posited_dignity(code, sign_idx):
    if code == "ASC":
        return "-"
    if code in EXALTATION_SIGN and sign_idx == EXALTATION_SIGN[code]:
        return "Exalted"
    if code in DEBILITATION_SIGN and sign_idx == DEBILITATION_SIGN[code]:
        return "Debilitated"
    if code in OWN_SIGNS and sign_idx in OWN_SIGNS[code]:
        return "Own Sign"
    lord = SIGN_LORDS_3L[sign_idx]
    if lord == code:
        return "Own Sign"
    if lord in NATURAL_FRIENDS.get(code, set()):
        return "Friendly"
    if lord in NATURAL_ENEMIES.get(code, set()):
        return "Enemy"
    return "Neutral"

def get_star_fields_compact(sidereal_deg):
    lon = sidereal_deg % 360.0
    nak_span = 360.0 / 27.0
    nak_idx = int(lon // nak_span)
    pada = int(((lon % nak_span) / (nak_span / 4.0))) + 1
    return NAKSHATRAS[nak_idx], pada, STAR_LORDS_3L[nak_idx]

def get_star_fields(sidereal_deg):
    nak_name, pada, star_lord = get_star_fields_compact(sidereal_deg)
    return f"{nak_name} (P{pada})", star_lord

def get_d9_longitude(sidereal_deg):
    lon = sidereal_deg % 360.0
    sign_idx = int(lon // 30.0)
    deg_in_sign = lon % 30.0
    nav_span = 30.0 / 9.0
    nav_idx = int(deg_in_sign // nav_span)
    d9_deg_in_sign = ((deg_in_sign % nav_span) / nav_span) * 30.0
    mod = sign_idx % 3
    start_sign = sign_idx if mod == 0 else ((sign_idx + 8) % 12 if mod == 1 else (sign_idx + 4) % 12)
    return ((start_sign + nav_idx) % 12) * 30.0 + d9_deg_in_sign

def get_divisional_longitude(sidereal_deg, div_code):
    code = div_code.upper().strip()
    if code == "D1": return sidereal_deg % 360.0
    if code == "D9": return get_d9_longitude(sidereal_deg)
    lon = sidereal_deg % 360.0
    s = int(lon // 30.0)
    deg = lon % 30.0
    odd = (s % 2 == 0)

    if code == "D2":
        ns = (4 if deg < 15.0 else 3) if odd else (3 if deg < 15.0 else 4)
    elif code == "D3":
        ns = (s + int(deg // 10.0) * 4) % 12
    elif code == "D4":
        ns = (s + int(deg // 7.5) * 3) % 12
    elif code == "D7":
        part = min(int(deg // (30.0 / 7.0)), 6)
        ns = ((s if odd else (s + 6) % 12) + part) % 12
    elif code == "D10":
        part = min(int(deg // 3.0), 9)
        ns = ((s if odd else (s + 8) % 12) + part) % 12
    elif code == "D12":
        ns = (s + min(int(deg // 2.5), 11)) % 12
    elif code == "D16":
        part = min(int(deg // (30.0 / 16.0)), 15)
        mod = s % 3
        ns = ((0 if mod == 0 else (4 if mod == 1 else 8)) + part) % 12
    elif code == "D20":
        part = min(int(deg // 1.5), 19)
        mod = s % 3
        ns = ((0 if mod == 0 else (8 if mod == 1 else 4)) + part) % 12
    elif code == "D24":
        part = min(int(deg // 1.25), 23)
        ns = ((4 if odd else 3) + part) % 12
    elif code == "D27":
        part = min(int(deg // (30.0 / 27.0)), 26)
        mod = s % 4
        ns = ((0 if mod == 0 else (3 if mod == 1 else (6 if mod == 2 else 9))) + part) % 12
    elif code == "D30":
        if odd:
            ns = 0 if deg < 5 else (10 if deg < 10 else (8 if deg < 18 else (2 if deg < 25 else 6)))
        else:
            ns = 1 if deg < 5 else (5 if deg < 12 else (11 if deg < 20 else (9 if deg < 25 else 7)))
    elif code == "D45":
        part = min(int(deg // (30.0 / 45.0)), 44)
        mod = s % 3
        ns = ((0 if mod == 0 else (4 if mod == 1 else 8)) + part) % 12
    elif code == "D60":
        ns = (s + min(int(deg // 0.5), 59)) % 12
    else:
        return lon
    return ns * 30.0 + deg

def _elongation_diff(jd_ut):
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    sun_pos, _ = swe.calc_ut(jd_ut, swe.SUN, swe.FLG_SIDEREAL)
    moon_pos, _ = swe.calc_ut(jd_ut, swe.MOON, swe.FLG_SIDEREAL)
    return (moon_pos[0] - sun_pos[0]) % 360.0

def find_preceding_new_moon_jd(jd_ut):
    diff = _elongation_diff(jd_ut)
    jd_guess = jd_ut - (diff / 360.0) * 29.530588
    lo, hi = jd_guess - 2.0, jd_guess + 2.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        d = _elongation_diff(mid)
        signed_d = d - 360.0 if d > 180.0 else d
        if signed_d < 0: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)

def compute_panchanga_exact(natal_jd_ut, sun_sid, moon_sid):
    diff = (moon_sid - sun_sid) % 360.0
    tithi_idx = int(diff // 12.0)
    paksha = "Shukla Paksha" if tithi_idx < 15 else "Krishna Paksha"
    tithi_num = (tithi_idx % 15) + 1
    if tithi_idx == 14: tithi_name = "Purnima"
    elif tithi_idx == 29: tithi_name = "Amavasya"
    else: tithi_name = TITHI_NAMES[tithi_num - 1]
    tithi_str = f"{paksha.split()[0]} {tithi_name} ({tithi_num})"

    nm_jd = find_preceding_new_moon_jd(natal_jd_ut)
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    nm_sun, _ = swe.calc_ut(nm_jd, swe.SUN, swe.FLG_SIDEREAL)
    nm_sun_sign = int((nm_sun[0] % 360.0) // 30.0)
    masam = MASAM_BY_NM_SUN_SIGN[nm_sun_sign]
    return RITHU_BY_MASAM[masam], masam, paksha, tithi_str

def get_axis_pair(s1, s2):
    d = ((s2 - s1) % 12) + 1
    inv = ((s1 - s2) % 12) + 1
    a, b = sorted((d, inv))
    return f"{a}/{b}", (a, b)

def is_bad_axis(axis_tuple):
    return axis_tuple in {(2, 12), (6, 8)}

def build_d1_d9_axis_analysis(natal_bodies, asc_sign_idx):
    d1_signs = {code: int((lon % 360.0) // 30.0) for code, lon in natal_bodies}
    d9_signs = {code: int((get_d9_longitude(lon) % 360.0) // 30.0) for code, lon in natal_bodies}

    self_rows = []
    for code, _ in natal_bodies:
        s1, s9 = d1_signs[code], d9_signs[code]
        axis_str, axis_tup = get_axis_pair(s1, s9)
        if axis_tup == (1, 1):
            status = "Good (Vargottama — very stable)"
        elif axis_tup == (5, 9):
            status = "Good (Trine gain)"
        elif axis_tup == (7, 7):
            own = code in OWN_SIGNS and s9 in OWN_SIGNS[code]
            status = "Good (Moves to own sign)" if own else ("Good (Strong foundation)" if code == "ASC" else "Good (7th / Opposite balance)")
        elif axis_tup == (1, 7):
            own = code in OWN_SIGNS and s9 in OWN_SIGNS[code]
            status = "Good (Moves to own sign)" if own else ("Good (Strong foundation)" if code == "ASC" else "Good (Balanced)")
        elif axis_tup in {(4, 10), (3, 11)}:
            status = "Good (Supportive shift)"
        elif axis_tup == (2, 12):
            d_raw = ((s9 - s1) % 12) + 1
            status = f"Bad ({'12th' if d_raw == 12 else '2nd'} from D1; loses directional punch)"
        else:
            d_raw = ((s9 - s1) % 12) + 1
            status = f"Bad ({'6th' if d_raw == 6 else '8th'} from D1; internal friction)"
        self_rows.append((PLANET_FULL_NAME[code], SIGNS_ENGLISH[s1], SIGNS_ENGLISH[s9], axis_str, status))

    def house_lord(h_num):
        return SIGN_LORDS_3L[(asc_sign_idx + h_num - 1) % 12]

    def planet_roles(p_code):
        return "/".join(f"{h}L" for h in range(1, 13) if house_lord(h) == p_code)

    l1, l2, l5, l7, l9, l10, l11 = (
        house_lord(1), house_lord(2), house_lord(5), house_lord(7),
        house_lord(9), house_lord(10), house_lord(11)
    )
    functional_defs = [
        ("Self & Luck / Dharma", l1, l9),
        ("Self & Mind / Creativity", l1, l5),
        ("Self & Wealth", l1, l2),
        ("Self & Gains / Desires", l1, l11),
        ("Self & Career / Marriage", l1, l7),
        ("Career & Marriage", l10, l7),
    ]
    func_rows, seen_pairs = [], set()
    for life_area, p1, p2 in functional_defs:
        if p1 == p2 or (p1, p2) in seen_pairs: continue
        seen_pairs.add((p1, p2))
        a1_str, a1_tup = get_axis_pair(d1_signs[p1], d1_signs[p2])
        a9_str, a9_tup = get_axis_pair(d9_signs[p1], d9_signs[p2])
        b1, b9 = is_bad_axis(a1_tup), is_bad_axis(a9_tup)
        if not b1 and not b9:
            verdict = "Excellent: Consistent mutual support across both charts." if (
                a1_tup in {(1, 7), (5, 9), (1, 1), (7, 7)} and a9_tup in {(1, 7), (5, 9), (1, 1), (3, 11), (7, 7)}
            ) else "Good: Practical cooperation in D1 and D9."
        elif not b1 and b9:
            verdict = "Mixed: Strong in D1, but requires extra effort/compromise in D9."
        elif b1 and not b9:
            verdict = "Improves: Initial friction in D1, resolves into growth in D9."
        else:
            verdict = f"Challenging: Persistent {a1_str}/{a9_str} friction in both D1 and D9."
        pair_label = f"{PLANET_FULL_NAME[p1]} ({planet_roles(p1)}) – {PLANET_FULL_NAME[p2]} ({planet_roles(p2)})"
        func_rows.append((life_area, pair_label, a1_str, a9_str, verdict))

    planet_codes = [c for c, _ in natal_bodies if c != "ASC"]
    persistent, resolves, d9_friction, harmonious = [], [], [], []
    for i in range(len(planet_codes)):
        for j in range(i + 1, len(planet_codes)):
            p1, p2 = planet_codes[i], planet_codes[j]
            s1_d1, s2_d1 = d1_signs[p1], d1_signs[p2]
            s1_d9, s2_d9 = d9_signs[p1], d9_signs[p2]
            a1_str, a1_tup = get_axis_pair(s1_d1, s2_d1)
            a9_str, a9_tup = get_axis_pair(s1_d9, s2_d9)
            b1, b9 = is_bad_axis(a1_tup), is_bad_axis(a9_tup)
            n1, n2 = PLANET_FULL_NAME[p1], PLANET_FULL_NAME[p2]

            if b1 and b9:
                shift = "and" if a1_str == a9_str else "shifting to"
                persistent.append(f"<b>{n1} – {n2}:</b> {a1_str} in D1 ({SIGNS_ENGLISH[s1_d1]}–{SIGNS_ENGLISH[s2_d1]}) {shift} {a9_str} in D9 ({SIGNS_ENGLISH[s1_d9]}–{SIGNS_ENGLISH[s2_d9]}).")
            elif b1 and not b9:
                resolves.append(f"<b>{n1} – {n2}:</b> {a1_str} in D1 ({SIGNS_ENGLISH[s1_d1]}–{SIGNS_ENGLISH[s2_d1]}) → {a9_str} in D9 ({SIGNS_ENGLISH[s1_d9]}–{SIGNS_ENGLISH[s2_d9]}).")
            elif (not b1) and b9:
                d9_friction.append(f"<b>{n1} – {n2}:</b> {a1_str} in D1 → {a9_str} in D9.")
            else:
                harmonious.append(f"<b>{n1} – {n2}:</b> {a1_str} (D1) & {a9_str} (D9)")

    return {
        "asc_name": SIGNS_ENGLISH[asc_sign_idx],
        "lagna_lord_name": PLANET_FULL_NAME[l1],
        "self_rows": self_rows, "func_rows": func_rows,
        "persistent": persistent, "resolves": resolves,
        "d9_friction": d9_friction, "harmonious": harmonious,
    }

def compute_planet_benefic_rows(natal_bodies, asc_sign_idx):
    d1_signs = {code: int((lon % 360.0) // 30.0) for code, lon in natal_bodies}
    d9_signs = {code: int((get_d9_longitude(lon) % 360.0) // 30.0) for code, lon in natal_bodies}
    body_houses = {code: get_house_num(d1_signs[code], asc_sign_idx) for code, _ in natal_bodies}
    aspects_map = {
        code: sorted({((h - 1 + off - 1) % 12) + 1 for off in ASPECT_OFFSETS.get(code, [7])})
        for code, h in body_houses.items()
    }
    planet_codes = [c for c, _ in natal_bodies if c != "ASC"]
    rows = []
    for code in planet_codes:
        s1, s9 = d1_signs[code], d9_signs[code]
        h_num = body_houses[code]
        _, axis_tup = get_axis_pair(s1, s9)
        good_score, bad_score = 45.0, 20.0

        if code in EXALTATION_SIGN and s1 == EXALTATION_SIGN[code]: good_score += 22.0; bad_score -= 8.0
        elif code in OWN_SIGNS and s1 in OWN_SIGNS[code]: good_score += 18.0; bad_score -= 6.0
        elif code in DEBILITATION_SIGN and s1 == DEBILITATION_SIGN[code]: good_score -= 18.0; bad_score += 22.0

        if h_num in {1, 5, 9}: good_score += 10.0; bad_score -= 4.0
        elif h_num in {4, 7, 10}: good_score += 6.0
        elif h_num in {6, 8, 12}: good_score -= 10.0; bad_score += 14.0

        if axis_tup in {(1, 1), (5, 9)}: good_score += 14.0; bad_score -= 5.0
        elif axis_tup in {(1, 7), (7, 7), (4, 10), (3, 11)}: good_score += 8.0; bad_score -= 2.0
        elif axis_tup in {(6, 8), (2, 12)}: good_score -= 12.0; bad_score += 16.0

        for other in planet_codes:
            if other != code and h_num in aspects_map[other]:
                if other in BENEFIC_PLANETS: good_score += 5.0; bad_score -= 2.0
                elif other in MALEFIC_PLANETS: good_score -= 3.0; bad_score += 5.0

        good_for, bad_for = [], []
        for other in planet_codes:
            if other == code: continue
            _, a1_tup = get_axis_pair(s1, d1_signs[other])
            _, a9_tup = get_axis_pair(s9, d9_signs[other])
            bad_d1, bad_d9 = is_bad_axis(a1_tup), is_bad_axis(a9_tup)
            if bad_d1 and bad_d9: bad_for.append(fmt_title_case_3l(other))
            elif (not bad_d1) and (not bad_d9) and a1_tup in {(1, 1), (1, 7), (7, 7), (5, 9), (3, 11), (4, 10)}:
                good_for.append(fmt_title_case_3l(other))

        rows.append((
            fmt_title_case_3l(code),
            f"{int(round(max(5.0, min(95.0, good_score))))}%",
            f"{int(round(max(5.0, min(90.0, bad_score))))}%",
            ", ".join(good_for) if good_for else "-",
            ", ".join(bad_for) if bad_for else "-",
        ))
    return rows

def build_row(code, sidereal_deg, asc_sign_idx=None, div_code="D1", blank_house=False):
    lon = get_divisional_longitude(sidereal_deg, div_code) if not blank_house else (sidereal_deg % 360.0)
    sign_idx = int(lon // 30.0)
    house = "" if blank_house else get_house_label(sign_idx, asc_sign_idx)
    deg = fmt_deg_in_sign(lon)
    sign = SIGNS_3L[sign_idx]
    sign_lord = SIGN_LORDS_3L[sign_idx]
    star, star_lord = get_star_fields(lon)
    return (code, house, deg, sign, sign_lord, star, star_lord)

def compute_sidereal_cusps(jd_ut, lat, lon, ayanamsa):
    try:
        cusps, _ = swe.houses_ex(jd_ut, lat, lon, b"P", swe.FLG_SIDEREAL)
        return [(c % 360.0) for c in cusps[:12]]
    except Exception:
        cusps, _ = swe.houses(jd_ut, lat, lon, b"P")
        return [((c - ayanamsa) % 360.0) for c in cusps[:12]]

def get_bhav_house_num(lon_deg, cusps_sid):
    p_lon = lon_deg % 360.0
    for i in range(12):
        start = cusps_sid[i]
        end = cusps_sid[(i + 1) % 12]
        span = (end - start) % 360.0
        if span == 0:
            span = 360.0
        offset = (p_lon - start) % 360.0
        if offset < span:
            return i + 1
    return 1

def build_bhav_chalit_rows(natal_bodies, cusps_sid, asc_sign_idx):
    rows = []
    for code, lon_val in natal_bodies:
        lon = lon_val % 360.0
        bhav_num = get_bhav_house_num(lon, cusps_sid)
        cusp_lon = cusps_sid[bhav_num - 1]
        sign_idx = int(lon // 30.0)
        d1_house = get_house_label(sign_idx, asc_sign_idx)
        deg = fmt_deg_in_sign(lon)
        sign = SIGNS_3L[sign_idx]
        sign_lord = SIGN_LORDS_3L[sign_idx]
        star, star_lord = get_star_fields(lon)
        cusp_str = f"{SIGNS_3L[int(cusp_lon // 30.0)]} {fmt_deg_in_sign(cusp_lon)}"
        rows.append((code, f"{bhav_num}H", d1_house, cusp_str, deg, sign, sign_lord, star, star_lord))
    return rows

def build_transit_custom_rows(transit_planets, natal_asc_sign_idx, natal_moon_sign_idx):
    rows = []
    for code, lon_val in transit_planets:
        lon = lon_val % 360.0
        s_idx = int(lon // 30.0)
        deg = fmt_deg_in_sign(lon)
        sign_lord = SIGN_LORDS_3L[s_idx]
        sign_lord_str = f"{SIGNS_3L[s_idx]}({sign_lord})"

        nak_name, pada, star_lord = get_star_fields_compact(lon)
        star_str = f"{nak_name}{pada}({star_lord})"

        h_lagna = get_house_num(s_idx, natal_asc_sign_idx)
        lagna_str = f"{h_lagna}H from Lagna ({HOUSE_MEANINGS[h_lagna]})"

        h_moon = get_house_num(s_idx, natal_moon_sign_idx)
        mon_str = f"{h_moon}H from Mon"
        rows.append((code, deg, sign_lord_str, star_str, lagna_str, mon_str))
    return rows

def build_d1_aspects_rows(natal_bodies, asc_sign_idx):
    body_signs = {code: int((lon % 360.0) // 30.0) for code, lon in natal_bodies}
    body_houses = {code: get_house_num(s_idx, asc_sign_idx) for code, s_idx in body_signs.items()}
    aspects_map = {
        code: sorted({((h - 1 + off - 1) % 12) + 1 for off in ASPECT_OFFSETS.get(code, [7])})
        for code, h in body_houses.items()
    }
    rows = []
    for code, h_num in body_houses.items():
        posited = get_posited_dignity(code, body_signs[code])
        asp_str = ", ".join(f"{h}H" for h in aspects_map[code])
        by_p, by_h = [], []
        for other_code, other_h in body_houses.items():
            if other_code != code and h_num in aspects_map[other_code]:
                by_p.append(other_code)
                if other_h not in by_h: by_h.append(other_h)
        by_h.sort()
        rows.append((code, f"{h_num}H", posited, asp_str, ", ".join(f"{h}H" for h in by_h) if by_h else "-", ", ".join(by_p) if by_p else "-"))
    return rows

def is_strong_in_sign(code, sign_idx, d1_asc_sign_idx):
    if code in DEBILITATION_SIGN and sign_idx == DEBILITATION_SIGN[code]: return False
    if code in EXALTATION_SIGN and sign_idx == EXALTATION_SIGN[code]: return True
    if code in OWN_SIGNS and sign_idx in OWN_SIGNS[code]: return True
    return get_house_num(sign_idx, d1_asc_sign_idx) in {1, 4, 7, 10, 5, 9}

def build_d1_d9_strength_rows(natal_planet_longs, d1_asc_sign_idx):
    vargottama, both_strong, weak_d1_strong_d9, strong_d1_weak_d9, both_weak, pushkara = [], [], [], [], [], []
    d9_sign_map = {}
    for code, lon_val in natal_planet_longs:
        d1_lon = lon_val % 360.0
        d9_lon = get_d9_longitude(d1_lon)
        d1_s, d9_s = int(d1_lon // 30.0), int(d9_lon // 30.0)
        d9_sign_map[code] = d9_s
        if d1_s == d9_s: vargottama.append(code)
        if d9_s in PUSHKARA_NAVAMSA_SIGNS.get(d1_s, set()): pushkara.append(code)
        s_d1, s_d9 = is_strong_in_sign(code, d1_s, d1_asc_sign_idx), is_strong_in_sign(code, d9_s, d1_asc_sign_idx)
        if s_d1 and s_d9: both_strong.append(code)
        elif (not s_d1) and s_d9: weak_d1_strong_d9.append(code)
        elif s_d1 and (not s_d9): strong_d1_weak_d9.append(code)
        else: both_weak.append(code)

    t68, t212 = [], []
    codes = [c for c, _ in natal_planet_longs]
    for i in range(len(codes)):
        for j in range(i + 1, len(codes)):
            p1, p2 = codes[i], codes[j]
            s1, s2 = d9_sign_map[p1], d9_sign_map[p2]
            d12, d21 = ((s2 - s1) % 12) + 1, ((s1 - s2) % 12) + 1
            if 6 in (d12, d21) or 8 in (d12, d21): t68.append(f"{p1}-{p2}")
            if 2 in (d12, d21) or 12 in (d12, d21): t212.append(f"{p1}-{p2}")

    fmt = lambda lst: ", ".join(lst) if lst else "-"
    return [
        ("Vargottama", fmt(vargottama)), ("D1 & D9 Strong Planets", fmt(both_strong)),
        ("Weak D1 & Strong D9", fmt(weak_d1_strong_d9)), ("Strong D1 & Weak D9", fmt(strong_d1_weak_d9)),
        ("Weak D1 & Weak D9", fmt(both_weak)), ("6/8 Tension in D9", fmt(t68)),
        ("2/12 Tension in D9", fmt(t212)), ("Pushkara Navamsha", fmt(pushkara)),
    ]

def parse_date_flex(date_str, label="Date"):
    raw = (date_str or "").strip()
    parts = raw.split("-")
    if len(parts) != 3: raise ValueError(f"{label} must be dd-mm-yyyy or dd-mmm-yy.")
    dd = int(parts[0])
    m_part = parts[1].strip().lower()
    mm = int(m_part) if m_part.isdigit() else MONTHS.get(m_part[:3])
    if not mm: raise ValueError(f"Invalid month '{parts[1]}' in {label}.")
    y_part = parts[2].strip()
    yyyy = int(y_part)
    if len(y_part) <= 2: yyyy = 2000 + yyyy if yyyy < 50 else 1900 + yyyy
    d_obj = datetime(yyyy, mm, dd).date()
    return d_obj, fmt_dd_mmm_yy(d_obj)

def parse_time(time_str, allow_empty=False, fallback_dt=None):
    s = (time_str or "").strip()
    if not s:
        if allow_empty and fallback_dt is not None: return fallback_dt.hour, fallback_dt.minute, fallback_dt.second
        raise ValueError("Time is required in xx:xx:xx 24-hour format.")
    parts = s.split(":")
    if len(parts) not in (2, 3): raise ValueError("Time must be in xx:xx:xx 24-hour format.")
    hh, mi = int(parts[0]), int(parts[1])
    ss = int(parts[2]) if len(parts) == 3 and parts[2] != "" else 0
    if not (0 <= hh <= 23 and 0 <= mi <= 59 and 0 <= ss <= 59): raise ValueError("Time out of 24-hour range.")
    return hh, mi, ss

def parse_extra_charts(add_str):
    raw = (add_str or "").strip()
    if not raw: return []
    tokens = [t.strip().upper() for t in raw.split(",") if t.strip()]
    if len(tokens) > 3: raise ValueError("Add accepts at most 3 divisional charts separated by commas.")
    deduped = []
    for t in tokens:
        if t not in ALLOWED_DIV_CHARTS: raise ValueError(f"Unsupported chart '{t}'.")
        if t not in deduped: deduped.append(t)
    return deduped

def ist_datetime_to_jd_ut(ist_dt):
    utc_dt = ist_dt.astimezone(timezone.utc)
    return swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, utc_dt.hour + utc_dt.minute / 60.0 + utc_dt.second / 3600.0)

def compute_sidereal_planets(jd_ut):
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    planet_longs, rahu_sid = [], None
    for code, pid in PLANETS:
        pos, _ = swe.calc_ut(jd_ut, pid, swe.FLG_SIDEREAL | swe.FLG_SPEED)
        p_sid = pos[0] % 360.0
        if code == "RAH": rahu_sid = p_sid
        planet_longs.append((code, p_sid))
    if rahu_sid is not None: planet_longs.append(("KET", (rahu_sid + 180.0) % 360.0))
    return planet_longs

def expand_sub_dashas(parent_lord, start_dt, end_dt, ref_dt, prefix_parts, suffix_tag):
    total_days = (end_dt - start_dt).total_seconds() / 86400.0
    start_idx = DASHA_ORDER.index(parent_lord)
    cursor, items = start_dt, []
    for i in range(9):
        lord = DASHA_ORDER[(start_idx + i) % 9]
        sub_end = end_dt if i == 8 else (cursor + timedelta(days=total_days * (DASHA_YEARS[lord] / 120.0)))
        items.append({
            "label": f"{'-'.join(prefix_parts + [fmt_title_case_3l(lord)])} ({suffix_tag})",
            "lord": lord, "start": cursor, "end": sub_end,
            "range_str": f"{fmt_dd_mmm_yy(cursor)} to {fmt_dd_mmm_yy(sub_end)}",
            "status": get_dasha_status(cursor, sub_end, ref_dt)
        })
        cursor = sub_end
    return items

def pick_target_sub_dasha(items):
    return next((x for x in items if x["status"] == "Running"), None) or next((x for x in items if x["status"] == "Pending"), None) or items[-1]

def compute_dasha_hierarchy(moon_sid, birth_dt, ref_dt):
    DAYS_PER_YEAR = 365.25
    lon = moon_sid % 360.0
    nak_span = 360.0 / 27.0
    nak_idx = int(lon // nak_span)
    rem_fraction = 1.0 - ((lon % nak_span) / nak_span)
    start_lord_idx = nak_idx % 9
    first_lord = DASHA_ORDER[start_lord_idx]
    first_rem_days = rem_fraction * DASHA_YEARS[first_lord] * DAYS_PER_YEAR

    cursor, mahadashas = birth_dt, []
    for i in range(18):
        lord = DASHA_ORDER[(start_lord_idx + i) % 9]
        end_dt = cursor + timedelta(days=(first_rem_days if i == 0 else DASHA_YEARS[lord] * DAYS_PER_YEAR))
        mahadashas.append({"lord": lord, "start": cursor, "end": end_dt})
        cursor = end_dt

    active_md = next((md for md in mahadashas if md["start"] <= ref_dt < md["end"]), None)
    if active_md is None: active_md = mahadashas[0] if ref_dt < mahadashas[0]["start"] else mahadashas[-1]

    md_lord = active_md["lord"]
    md_tc = fmt_title_case_3l(md_lord)
    ad_items = expand_sub_dashas(md_lord, active_md["start"], active_md["end"], ref_dt, [md_tc], "AD")
    target_ad = pick_target_sub_dasha(ad_items)
    ad_tc = fmt_title_case_3l(target_ad["lord"])
    pd_items = expand_sub_dashas(target_ad["lord"], target_ad["start"], target_ad["end"], ref_dt, [md_tc, ad_tc], "PD")
    target_pd = pick_target_sub_dasha(pd_items)
    pd_tc = fmt_title_case_3l(target_pd["lord"])
    sd_items = expand_sub_dashas(target_pd["lord"], target_pd["start"], target_pd["end"], ref_dt, [md_tc, ad_tc, pd_tc], "SD")

    next_pd = next((x for x in pd_items if x["start"] >= target_pd["end"]), None)
    if next_pd is not None:
        next_transition = f"{fmt_dd_mmm_yy(target_pd['end'])} → {md_tc}-{ad_tc}-{fmt_title_case_3l(next_pd['lord'])}"
    else:
        next_ad = next((x for x in ad_items if x["start"] >= target_ad["end"]), None)
        if next_ad is not None:
            next_transition = f"{fmt_dd_mmm_yy(target_ad['end'])} → {md_tc}-{fmt_title_case_3l(next_ad['lord'])}"
        else:
            next_transition = f"{fmt_dd_mmm_yy(active_md['end'])} → Next Maha Dasha"

    return {
        "md_lord": md_lord, "ad_lord": target_ad["lord"], "pd_lord": target_pd["lord"],
        "pd_end": target_pd["end"], "next_transition": next_transition,
        "md_text": f"{md_tc} maha dasa {fmt_dd_mmm_yy(active_md['start'])} to {fmt_dd_mmm_yy(active_md['end'])}",
        "md_status": get_dasha_status(active_md["start"], active_md["end"], ref_dt),
        "ad_items": ad_items,
        "pd_heading": f"Pratyantara dasa details (PD) — {md_tc}-{ad_tc}",
        "pd_items": pd_items,
        "sd_heading": f"Sookshma dasa details (SD) — {md_tc}-{ad_tc}-{pd_tc}",
        "sd_items": sd_items,
    }

def _dignity_modifier(planet_code, sign_idx):
    if planet_code in EXALTATION_SIGN and sign_idx == EXALTATION_SIGN[planet_code]:
        return 2.0
    if planet_code in DEBILITATION_SIGN and sign_idx == DEBILITATION_SIGN[planet_code]:
        return -2.0
    return 0.0

def _owned_houses_score(owned_houses):
    if not owned_houses:
        return 0.0
    vals = [HOUSE_BASE_SCORE.get(h, 0.0) for h in owned_houses]
    avg = sum(vals) / len(vals)
    if 8 in owned_houses and len(owned_houses) > 1:
        avg -= 1.0
    return avg

def _rating_label(score):
    if score >= 7.0: return "Very Good"
    if score >= 5.5: return "Good"
    if score >= 4.0: return "Mixed"
    return "Challenging"

def build_period_rating_summary(dasha_data, natal_bodies, asc_sign_idx):
    d1_signs = {code: int((lon % 360.0) // 30.0) for code, lon in natal_bodies}
    d1_houses = {code: get_house_num(sign_idx, asc_sign_idx) for code, sign_idx in d1_signs.items() if code != "ASC"}
    star_lords = {
        code: get_star_fields_compact(lon)[2]
        for code, lon in natal_bodies if code != "ASC"
    }
    owned_houses = {
        code: [h for h in range(1, 13) if SIGN_LORDS_3L[(asc_sign_idx + h - 1) % 12] == code]
        for code in d1_houses
    }
    disp_lord = {code: SIGN_LORDS_3L[d1_signs[code]] for code in d1_houses}

    lords = [
        ("MD", dasha_data["md_lord"]),
        ("AD", dasha_data["ad_lord"]),
        ("PD", dasha_data["pd_lord"]),
    ]

    lord_lines = []
    weighted_scores = []
    lord_weights = {"MD": 0.50, "AD": 0.30, "PD": 0.20}
    house_totals = {h: 0.0 for h in range(1, 13)}
    planet_totals = {}

    def add_planet_pct(code, val):
        planet_totals[code] = planet_totals.get(code, 0.0) + val

    for tier, p_code in lords:
        tier_w = lord_weights[tier]
        p_occ_h = d1_houses.get(p_code, 1)
        p_own_hs = owned_houses.get(p_code, [])
        sl_code = star_lords.get(p_code, p_code)
        sl_occ_h = d1_houses.get(sl_code, 1)
        sl_own_hs = owned_houses.get(sl_code, [])

        house_totals[sl_occ_h] += tier_w * 40.0
        house_totals[p_occ_h] += tier_w * 25.0
        if sl_own_hs:
            share = (tier_w * 20.0) / len(sl_own_hs)
            for h in sl_own_hs:
                house_totals[h] += share
        if p_own_hs:
            share = (tier_w * 15.0) / len(p_own_hs)
            for h in p_own_hs:
                house_totals[h] += share
        else:
            d_code = disp_lord.get(p_code, "SAT")
            house_totals[d1_houses.get(d_code, 1)] += tier_w * 15.0

        add_planet_pct(sl_code, tier_w * 40.0)
        add_planet_pct(p_code, tier_w * 25.0)
        if sl_own_hs:
            add_planet_pct(sl_code, tier_w * 20.0)
        if p_own_hs:
            add_planet_pct(p_code, tier_w * 15.0)
        else:
            d_code = disp_lord.get(p_code, "SAT")
            add_planet_pct(d_code, tier_w * 15.0)

        if p_own_hs:
            own_str = "/".join(f"{h}H" for h in p_own_hs)
            direct_part = f"{p_occ_h}H (Occ-25%), {own_str} (Own-15%)"
            p_own_score = _owned_houses_score(p_own_hs)
        else:
            d_code = disp_lord.get(p_code, "SAT")
            direct_part = f"{p_occ_h}H (Occ-25%), {d_code} (Disp-15%)"
            p_own_score = HOUSE_BASE_SCORE.get(d1_houses.get(d_code, 1), 0.0)

        if sl_own_hs:
            sl_own_str = "/".join(f"{h}H" for h in sl_own_hs)
            via_part = f"Via Star Lord {sl_code}: {sl_occ_h}H (Occ-40%), {sl_own_str} (Own-20%)"
            sl_own_score = _owned_houses_score(sl_own_hs)
        else:
            via_part = f"Via Star Lord {sl_code}: {sl_occ_h}H (Occ-40%)"
            sl_own_score = 0.0

        sl_occ_adj = HOUSE_BASE_SCORE.get(sl_occ_h, 0.0) + _dignity_modifier(sl_code, d1_signs.get(sl_code, 0))
        p_occ_adj = HOUSE_BASE_SCORE.get(p_occ_h, 0.0) + _dignity_modifier(p_code, d1_signs.get(p_code, 0))

        raw_lord_score = (
            0.40 * sl_occ_adj +
            0.25 * p_occ_adj +
            0.20 * sl_own_score +
            0.15 * p_own_score
        )
        scaled_lord = max(0.0, min(10.0, (raw_lord_score + 10.0) / 2.0))
        weighted_scores.append(tier_w * scaled_lord)

        lord_lines.append(f"{fmt_title_case_3l(p_code)} ({tier}): Direct: {direct_part} | {via_part}")

    period_rating = round(sum(weighted_scores), 1)
    rating_label = _rating_label(period_rating)

    md, ad, pd = dasha_data["md_lord"], dasha_data["ad_lord"], dasha_data["pd_lord"]
    next_parts = dasha_data["next_transition"].split(" → ")
    if len(next_parts) == 2:
        next_label = f"{next_parts[0]} → {'-'.join(w.capitalize() for w in next_parts[1].split('-'))}"
    else:
        next_label = dasha_data["next_transition"]

    ranked_houses = sorted(
        ((h, val) for h, val in house_totals.items() if val > 0.0),
        key=lambda x: (-x[1], x[0])
    )
    houses_str = "; ".join(f"{h}H={int(round(val))}%" for h, val in ranked_houses) if ranked_houses else "-"

    ranked_planets = sorted(
        ((c, val) for c, val in planet_totals.items() if val > 0.0),
        key=lambda x: (-x[1], x[0])
    )
    planets_str = "; ".join(f"{fmt_title_case_3l(c)}={int(round(val))}%" for c, val in ranked_planets) if ranked_planets else "-"

    return {
        "active_period": f"{md} (MD) – {ad} (AD) – {pd} (PD) (until {fmt_dd_mmm_yy(dasha_data['pd_end'])})",
        "lord_lines": lord_lines,
        "rating_line": f"Period Rating: {rating_label} (+{period_rating:.1f} / 10) | Next Transition: {next_label}",
        "houses_line": f"Houses: {houses_str}",
        "planets_line": f"Planets: {planets_str}",
    }

def calculate_chart(data):
    d_obj, formatted_dob = parse_date_flex(data["dob"], "DOB")
    hh, mi, ss = parse_time(data["time"], allow_empty=False)
    formatted_time = f"{hh:02d}:{mi:02d}:{ss:02d}"
    lat, lon = float(data["lat_n"]), float(data["lon_e"])
    extra_charts = parse_extra_charts(data.get("add_charts", ""))
    show_mode = (data.get("show_mode") or "all").strip().lower()

    now_ist = datetime.now(IST)
    tr_date_str = (data.get("transit_date") or "").strip()
    tr_d_obj = parse_date_flex(tr_date_str, "Transit Date")[0] if tr_date_str else now_ist.date()
    p_hh, p_mi, p_ss = parse_time(data.get("transit_time", ""), allow_empty=True, fallback_dt=now_ist)
    ref_ist_dt = datetime(tr_d_obj.year, tr_d_obj.month, tr_d_obj.day, p_hh, p_mi, p_ss, tzinfo=IST)

    natal_ist_dt = datetime(d_obj.year, d_obj.month, d_obj.day, hh, mi, ss, tzinfo=IST)
    natal_jd_ut = ist_datetime_to_jd_ut(natal_ist_dt)

    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    ayanamsa = swe.get_ayanamsa_ut(natal_jd_ut)
    cusps_sid = compute_sidereal_cusps(natal_jd_ut, lat, lon, ayanamsa)
    asc_sid = cusps_sid[0]
    asc_sign_idx = int(asc_sid // 30.0)

    natal_planets = compute_sidereal_planets(natal_jd_ut)
    natal_bodies = [("ASC", asc_sid)] + natal_planets

    sun_sid = next(v for c, v in natal_planets if c == "SUN")
    moon_sid = next(v for c, v in natal_planets if c == "MON")
    moon_sign_idx = int(moon_sid // 30.0)
    moon_star, moon_star_lord = get_star_fields(moon_sid)
    _, asc_star_lord = get_star_fields(asc_sid)

    rithu, masam, paksha, tithi_str = compute_panchanga_exact(natal_jd_ut, sun_sid, moon_sid)

    charts_to_render = [
        ("D1", f"D1 (Rashi Chart) ({formatted_dob}; {formatted_time})"),
        ("D9", f"D9 (Navamsha Chart) ({formatted_dob}; {formatted_time})"),
    ]
    for code in extra_charts:
        charts_to_render.append((code, f"{DIV_CHART_TITLES[code]} ({formatted_dob}; {formatted_time})"))

    chart_tables = []
    for code, title in charts_to_render:
        div_asc_idx = int(get_divisional_longitude(asc_sid, code) // 30.0)
        rows = [build_row(p_code, p_lon, div_asc_idx, div_code=code, blank_house=False) for p_code, p_lon in natal_bodies]
        chart_tables.append((title, rows))

    d1_aspects_rows = build_d1_aspects_rows(natal_bodies, asc_sign_idx)
    bhav_chalit_rows = build_bhav_chalit_rows(natal_bodies, cusps_sid, asc_sign_idx)
    d1_d9_strength_rows = build_d1_d9_strength_rows(natal_planets, asc_sign_idx)
    axis_analysis = build_d1_d9_axis_analysis(natal_bodies, asc_sign_idx)

    ref_jd_ut = ist_datetime_to_jd_ut(ref_ist_dt)
    transit_planets = compute_sidereal_planets(ref_jd_ut)
    transit_rows = build_transit_custom_rows(transit_planets, asc_sign_idx, moon_sign_idx)

    benefic_rows = compute_planet_benefic_rows(natal_bodies, asc_sign_idx)
    dasha_data = compute_dasha_hierarchy(moon_sid, natal_ist_dt, ref_ist_dt)
    period_summary = build_period_rating_summary(dasha_data, natal_bodies, asc_sign_idx)

    return {
        "show_mode": show_mode,
        "dob": formatted_dob, "time": formatted_time, "day_name": natal_ist_dt.strftime("%A"),
        "coord": f"{lat:.2f}°N, {lon:.2f}°E",
        "rithu": rithu, "masam": masam, "paksha": paksha, "tithi": tithi_str,
        "rasi_line": (
            f"<b>Rasi:</b> {SIGNS_SANSKRIT[moon_sign_idx]} ({SIGNS_ENGLISH[moon_sign_idx]}); "
            f"<b>Sign-Lord:</b> {SIGN_LORDS_3L[moon_sign_idx]}; "
            f"<b>Nakshatra:</b> {moon_star}; <b>Star lord:</b> {moon_star_lord}"
        ),
        "asc_line": (
            f"<b>Asc sign:</b> {SIGNS_SANSKRIT[asc_sign_idx]} ({SIGNS_ENGLISH[asc_sign_idx]}); "
            f"<b>Sign lord:</b> {SIGN_LORDS_3L[asc_sign_idx]}; <b>Star-lord:</b> {asc_star_lord}"
        ),
        "chart_tables": chart_tables,
        "d1_aspects_title": f"D1 Aspects ({formatted_dob}; {formatted_time})",
        "d1_aspects_rows": d1_aspects_rows,
        "bhav_chalit_title": f"Bhav Chalit ({formatted_dob}; {formatted_time})",
        "bhav_chalit_rows": bhav_chalit_rows,
        "d1_d9_strength_title": f"D1-D9 Strength ({formatted_dob}; {formatted_time})",
        "d1_d9_strength_rows": d1_d9_strength_rows,
        "axis_analysis": axis_analysis,
        "transit_title": f"Transit ({fmt_dd_mmm_yy(ref_ist_dt)} {fmt_hh_mm_ss(ref_ist_dt)})",
        "transit_rows": transit_rows,
        "benefic_title": f"Planet Benefic Table ({formatted_dob}; {formatted_time})",
        "benefic_rows": benefic_rows,
        "dasha_data": dasha_data,
        "period_summary": period_summary,
    }

def render_chart_table(title, rows):
    tr_html = "".join(
        f"<tr><td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:700;'>{p}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{h}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-family:monospace;'>{d}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{s}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{sl}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;'>{st}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{nl}</td></tr>"
        for p, h, d, s, sl, st, nl in rows
    )
    return f"""
    <div style="margin-top:14px;">
      <div style="font-size:13px;font-weight:700;color:#0f172a;margin-bottom:6px;">{title}</div>
      <table style="width:100%;border-collapse:collapse;font-size:13px;text-align:left;">
        <thead><tr style="background:#f1f5f9;color:#0f172a;">
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Planet</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">House</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Deg</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Sign</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Sign Lord</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Star</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Star Lord</th>
        </tr></thead><tbody>{tr_html}</tbody>
      </table>
    </div>"""

def render_bhav_chalit_table(title, rows):
    tr_html = "".join(
        f"<tr><td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:700;'>{p}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{bh}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;color:{'#b45309' if bh != d1h else '#0f172a'};'>{d1h}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-family:monospace;'>{cp}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-family:monospace;'>{d}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{s}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{sl}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;'>{st}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{nl}</td></tr>"
        for p, bh, d1h, cp, d, s, sl, st, nl in rows
    )
    return f"""
    <div style="margin-top:14px;">
      <div style="font-size:13px;font-weight:700;color:#0f172a;margin-bottom:6px;">{title}</div>
      <table style="width:100%;border-collapse:collapse;font-size:13px;text-align:left;">
        <thead><tr style="background:#f1f5f9;color:#0f172a;">
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Planet</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Bhav</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">D1</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Cusp Start</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Deg</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Sign</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Sign Lord</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Star</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Star Lord</th>
        </tr></thead><tbody>{tr_html}</tbody>
      </table>
    </div>"""

def render_transit_table(title, rows):
    tr_html = "".join(
        f"<tr><td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:700;'>{p}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-family:monospace;'>{d}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{sl}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;'>{st}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;'>{lg}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{mn}</td></tr>"
        for p, d, sl, st, lg, mn in rows
    )
    return f"""
    <div style="margin-top:14px;">
      <div style="font-size:13px;font-weight:700;color:#0f172a;margin-bottom:6px;">{title}</div>
      <table style="width:100%;border-collapse:collapse;font-size:13px;text-align:left;">
        <thead><tr style="background:#f1f5f9;color:#0f172a;">
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Planet</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Deg</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Sign(Lord)</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Star (lord)</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Lagna</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Mon</th>
        </tr></thead><tbody>{tr_html}</tbody>
      </table>
    </div>"""

def render_aspects_table(title, rows):
    dignity_color = {
        "Exalted": "#166534",
        "Own Sign": "#15803d",
        "Friendly": "#0369a1",
        "Neutral": "#334155",
        "Enemy": "#b45309",
        "Debilitated": "#991b1b",
    }
    tr_html = "".join(
        f"<tr><td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:700;'>{p}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{h}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;color:{dignity_color.get(pos, '#334155')};'>{pos}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-family:monospace;'>{a}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-family:monospace;'>{bh}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{bp}</td></tr>"
        for p, h, pos, a, bh, bp in rows
    )
    return f"""
    <div style="margin-top:14px;">
      <div style="font-size:13px;font-weight:700;color:#0f172a;margin-bottom:6px;">{title}</div>
      <table style="width:100%;border-collapse:collapse;font-size:13px;text-align:left;">
        <thead><tr style="background:#f1f5f9;color:#0f172a;">
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Planet</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">House</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Posited</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Aspects</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Aspected by</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Aspected by (P)</th>
        </tr></thead><tbody>{tr_html}</tbody>
      </table>
    </div>"""

def render_strength_table(title, rows):
    tr_html = "".join(
        f"<tr><td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:700;width:210px;'>{k}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:600;'>{v}</td></tr>"
        for k, v in rows
    )
    return f"""
    <div style="margin-top:14px;">
      <div style="font-size:13px;font-weight:700;color:#0f172a;margin-bottom:6px;">{title}</div>
      <table style="width:100%;border-collapse:collapse;font-size:13px;text-align:left;">
        <tbody>{tr_html}</tbody>
      </table>
    </div>"""

def render_benefic_table(title, rows):
    tr_html = "".join(
        f"<tr><td style='padding:6px 10px;border:1px solid #cbd5e1;font-weight:700;'>{p}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-family:monospace;color:#166534;font-weight:700;'>{g}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;font-family:monospace;color:#991b1b;font-weight:700;'>{b}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;'>{gf}</td>"
        f"<td style='padding:6px 10px;border:1px solid #cbd5e1;'>{bf}</td></tr>"
        for p, g, b, gf, bf in rows
    )
    return f"""
    <div style="margin-top:14px;">
      <div style="font-size:13px;font-weight:700;color:#0f172a;margin-bottom:6px;">{title}</div>
      <table style="width:100%;border-collapse:collapse;font-size:13px;text-align:left;">
        <thead><tr style="background:#f1f5f9;color:#0f172a;">
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Planet</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Good</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Bad</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Good for</th>
          <th style="padding:7px 10px;border:1px solid #cbd5e1;">Bad for</th>
        </tr></thead><tbody>{tr_html}</tbody>
      </table>
    </div>"""

def render_axis_analysis(ax):
    self_tr = "".join(
        f"<tr style='background:{'#fef2f2' if st.startswith('Bad') else '#f0fdf4'};'>"
        f"<td style='padding:6px 9px;border:1px solid #cbd5e1;font-weight:700;'>{p}</td>"
        f"<td style='padding:6px 9px;border:1px solid #cbd5e1;'>{d1}</td>"
        f"<td style='padding:6px 9px;border:1px solid #cbd5e1;'>{d9}</td>"
        f"<td style='padding:6px 9px;border:1px solid #cbd5e1;font-family:monospace;font-weight:700;'>{axis}</td>"
        f"<td style='padding:6px 9px;border:1px solid #cbd5e1;color:{'#991b1b' if st.startswith('Bad') else '#166534'};font-weight:600;'>{st}</td></tr>"
        for p, d1, d9, axis, st in ax["self_rows"]
    )
    func_tr = "".join(
        f"<tr><td style='padding:6px 9px;border:1px solid #cbd5e1;font-weight:700;'>{la}</td>"
        f"<td style='padding:6px 9px;border:1px solid #cbd5e1;'>{pl}</td>"
        f"<td style='padding:6px 9px;border:1px solid #cbd5e1;font-family:monospace;'>{a1}</td>"
        f"<td style='padding:6px 9px;border:1px solid #cbd5e1;font-family:monospace;'>{a9}</td>"
        f"<td style='padding:6px 9px;border:1px solid #cbd5e1;'>{v}</td></tr>"
        for la, pl, a1, a9, v in ax["func_rows"]
    )
    li = lambda items: "".join(f"<li style='margin:2px 0;'>{x}</li>" for x in items) if items else "<li>None</li>"
    return f"""
    <div style="margin-top:16px;padding:12px;border:1px solid #cbd5e1;border-radius:8px;background:#f8fafc;font-size:12.5px;line-height:1.5;">
      <div style="font-size:13.5px;font-weight:800;color:#0f172a;">1. D1-to-D9 Self-Movement Logic (Planet Strength Check)</div>
      <div style="color:#475569;margin:3px 0 8px;"><b>Rule:</b> Measure the sign distance from a planet's D1 sign to its own D9 sign. 1/1, 5/9, 4/10, 3/11, 1/7, and 7/7 preserve or boost strength; 6/8 and 2/12 weaken it.</div>
      <table style="width:100%;border-collapse:collapse;font-size:12.5px;text-align:left;background:#fff;">
        <thead><tr style="background:#e2e8f0;color:#0f172a;">
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">Planet / Point</th>
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">D1 Sign</th>
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">D9 Sign</th>
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">D1 → D9 Axis</th>
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">Status</th>
        </tr></thead><tbody>{self_tr}</tbody>
      </table>

      <div style="font-size:13.5px;font-weight:800;color:#0f172a;margin-top:14px;">2. Functional House-Lord Pairs (Life Area Check)</div>
      <div style="color:#475569;margin:3px 0 8px;"><b>Rule:</b> For a <b>{ax['asc_name']}</b> Ascendant (D1), check how the Lagna Lord ({ax['lagna_lord_name']}) relates to the key functional house lords in D1, and whether D9 improves or worsens that axis.</div>
      <table style="width:100%;border-collapse:collapse;font-size:12.5px;text-align:left;background:#fff;">
        <thead><tr style="background:#e2e8f0;color:#0f172a;">
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">Life Area</th>
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">Planet Pair (D1 Role)</th>
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">D1 Axis</th>
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">D9 Axis</th>
          <th style="padding:6px 9px;border:1px solid #cbd5e1;">Overall Verdict</th>
        </tr></thead><tbody>{func_tr}</tbody>
      </table>

      <div style="font-size:13.5px;font-weight:800;color:#0f172a;margin-top:14px;">3. Friction Pairs (6/8 and 2/12) Across All Planets</div>
      <div style="color:#475569;margin:3px 0 6px;"><b>Rule:</b> Flag any pair with 6/8 or 2/12 in D1 or D9, and check whether D9 resolves it (D1 Bad → D9 Good) or keeps it active (Persistent).</div>
      <div style="font-weight:700;color:#991b1b;margin-top:6px;">A. Persistent Friction (6/8 or 2/12 in BOTH D1 and D9)</div>
      <ul style="margin:3px 0 6px 18px;padding:0;">{li(ax['persistent'])}</ul>
      <div style="font-weight:700;color:#0369a1;margin-top:6px;">B. Friction in D1 that Resolves in D9 (D1 Bad → D9 Good)</div>
      <ul style="margin:3px 0 6px 18px;padding:0;">{li(ax['resolves'])}</ul>
      <div style="font-weight:700;color:#b45309;margin-top:6px;">C. Smooth in D1 but Friction in D9 (D1 Good → D9 Bad)</div>
      <ul style="margin:3px 0 6px 18px;padding:0;">{li(ax['d9_friction'])}</ul>

      <div style="font-size:13.5px;font-weight:800;color:#0f172a;margin-top:14px;">4. Consistently Harmonious Pairs (Good in BOTH D1 and D9)</div>
      <ul style="margin:4px 0 0 18px;padding:0;columns:2;column-gap:24px;">{li(ax['harmonious'])}</ul>
    </div>"""

def render_dasha_row(item):
    running = item["status"] == "Running"
    base_style = "display:flex;justify-content:space-between;align-items:center;gap:14px;padding:4px 8px;margin:2px 0;border-radius:4px;"
    style = base_style + (
        "background:#fef9c3;border:1px solid #eab308;color:#0f172a;font-weight:700;"
        if running else "border-bottom:1px dashed #e2e8f0;color:#334155;"
    )
    st_color = "#b45309;font-weight:800;" if running else ("#64748b;" if item["status"] == "Completed" else "#1e293b;")
    return f"<div style='{style}'><span style='min-width:230px;'>{item['label']}</span><span style='font-family:monospace;'>{item['range_str']}</span><span style='color:{st_color};min-width:85px;text-align:right;'>{item['status']}</span></div>"

def render_dasha_html(d, pd_sd_only=False):
    pd_block = f"""
      <div style="margin-top:{'4px' if pd_sd_only else '14px'};font-weight:700;color:#0f172a;margin-bottom:4px;">{d['pd_heading']}</div>
      <div style="max-width:580px;">{''.join(render_dasha_row(x) for x in d['pd_items'])}</div>
    """
    sd_block = f"""
      <div style="margin-top:14px;font-weight:700;color:#0f172a;margin-bottom:4px;">{d['sd_heading']}</div>
      <div style="max-width:580px;">{''.join(render_dasha_row(x) for x in d['sd_items'])}</div>
    """
    if pd_sd_only:
        return f"""
        <div style="margin-top:16px;padding-top:12px;border-top:1px solid #cbd5e1;font-size:13px;">
          {pd_block}
          {sd_block}
        </div>"""

    running = d["md_status"] == "Running"
    md_style = "display:inline-block;padding:5px 10px;border-radius:5px;font-weight:700;" + (
        "background:#fef9c3;border:1px solid #eab308;color:#0f172a;" if running else "color:#0f172a;"
    )
    badge = (
        " <span style='margin-left:8px;padding:1px 6px;border-radius:4px;background:#eab308;color:#0f172a;font-size:11px;font-weight:800;'>Running</span>"
        if running else f" <span style='color:#64748b;font-size:12px;'>({d['md_status']})</span>"
    )
    return f"""
    <div style="margin-top:16px;padding-top:12px;border-top:1px solid #cbd5e1;font-size:13px;">
      <div style="{md_style}">Maha dasa: {d['md_text']}{badge}</div>
      <div style="margin-top:12px;font-weight:700;color:#0f172a;margin-bottom:4px;">Antar dasa (AD) details:</div>
      <div style="max-width:580px;">{''.join(render_dasha_row(x) for x in d['ad_items'])}</div>
      {pd_block}
      {sd_block}
    </div>"""

def render_period_summary_html(ps):
    lord_lis = "".join(f"<li>{line}</li>" for line in ps["lord_lines"])
    houses_head, houses_tail = ps["houses_line"].split(":", 1)
    planets_head, planets_tail = ps["planets_line"].split(":", 1)
    return f"""
    <div style="margin-top:16px;padding:12px 14px;border:1px solid #cbd5e1;border-left:4px solid #d97706;border-radius:8px;background:#fffbeb;font-size:13px;line-height:1.65;color:#0f172a;">
      <div style="font-weight:800;margin-bottom:4px;">Active Period Rating &amp; House Activation Summary</div>
      <ul style="margin:0;padding-left:18px;">
        <li><b>Active Period:</b> {ps['active_period']}</li>
        {lord_lis}
        <li>{ps['rating_line']}</li>
        <li><b>{houses_head}:</b>{houses_tail}</li>
        <li><b>{planets_head}:</b>{planets_tail}</li>
      </ul>
    </div>"""

def render_result_html(res):
    if res.get("show_mode") == "transit_dasa":
        body_html = f"""
          {render_transit_table(res["transit_title"], res["transit_rows"])}
          {render_dasha_html(res["dasha_data"], pd_sd_only=True)}
          {render_period_summary_html(res["period_summary"])}
        """
    else:
        tables_html = "".join(render_chart_table(t, r) for t, r in res["chart_tables"])
        body_html = f"""
          <div style="padding-bottom:10px;margin-bottom:6px;border-bottom:1px solid #e2e8f0;font-size:13px;line-height:1.65;">
            <div style="display:flex;flex-wrap:wrap;gap:20px;">
              <div><b>DOB:</b> {res['dob']}</div>
              <div><b>Time:</b> {res['time']}</div>
              <div><b>Place:</b> {res['coord']}</div>
              <div><b>Day:</b> {res['day_name']}</div>
            </div>
            <div style="margin-top:4px;color:#0f172a;">{res['rasi_line']}</div>
            <div style="color:#0f172a;">{res['asc_line']}</div>
            <div style="display:flex;flex-wrap:wrap;gap:20px;margin-top:4px;color:#0f172a;">
              <div><b>Rithu:</b> {res['rithu']}</div>
              <div><b>Masam:</b> {res['masam']}</div>
              <div><b>Paksha:</b> {res['paksha']}</div>
              <div><b>Tithi:</b> {res['tithi']}</div>
            </div>
          </div>
          {tables_html}
          {render_aspects_table(res["d1_aspects_title"], res["d1_aspects_rows"])}
          {render_bhav_chalit_table(res["bhav_chalit_title"], res["bhav_chalit_rows"])}
          {render_strength_table(res["d1_d9_strength_title"], res["d1_d9_strength_rows"])}
          {render_axis_analysis(res["axis_analysis"])}
          {render_transit_table(res["transit_title"], res["transit_rows"])}
          {render_benefic_table(res["benefic_title"], res["benefic_rows"])}
          {render_dasha_html(res["dasha_data"], pd_sd_only=False)}
          {render_period_summary_html(res["period_summary"])}
        """

    return f"""
    <div class="va-report-wrap" style="font-family:'Segoe UI',Arial,sans-serif;max-width:900px;margin-top:14px;">
      <div class="va-report-card" style="background:#fff;border:1px solid #cbd5e1;border-radius:10px;padding:16px;color:#1e293b;box-shadow:0 2px 8px rgba(15,23,42,0.06);">
        {body_html}
      </div>
      <div style="margin-top:10px;display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
        <button type="button" onclick="window.vaOpenPdfType(this)" style="height:32px;padding:0 16px;background:#0f172a;color:#fbbf24;border:1px solid #334155;border-radius:6px;font-size:12.5px;font-weight:700;cursor:pointer;">Pdf-type</button>
        <button type="button" onclick="window.vaCopyReport(this)" style="height:32px;padding:0 16px;background:#1d4ed8;color:#ffffff;border:1px solid #1e40af;border-radius:6px;font-size:12.5px;font-weight:700;cursor:pointer;">Copy</button>
        <span class="va-copy-status" style="font-size:12px;color:#166534;font-weight:600;"></span>
      </div>
    </div>"""

out_area = widgets.Output()

def on_submit(payload):
    out_area.clear_output(wait=True)
    with out_area:
        try:
            display(HTML(render_result_html(calculate_chart(payload))))
        except Exception as e:
            display(HTML(f"<div style='color:#b91c1c;font-family:Arial,sans-serif;margin-top:10px;font-size:13px;'><b>Error:</b> {e}</div>"))

output.register_callback("astro.submit", on_submit)

ui_html = """
<style>
  .va-card { font-family: 'Segoe UI', Arial, sans-serif; max-width: 900px; background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); border-radius: 12px; padding: 18px 20px; color: #f8fafc; box-shadow: 0 6px 18px rgba(15,23,42,0.18); }
  .va-title { font-size: 14px; font-weight: 700; letter-spacing: 0.4px; color: #fbbf24; margin-bottom: 12px; }
  .va-row { display: flex; flex-wrap: wrap; gap: 14px; align-items: flex-end; margin-bottom: 10px; }
  .va-row:last-child { margin-bottom: 0; }
  .va-field { display: flex; flex-direction: column; gap: 4px; }
  .va-field label { font-size: 11px; font-weight: 600; color: #cbd5e1; letter-spacing: 0.2px; }
  .va-field input { height: 33px; padding: 4px 10px; border: 1px solid #475569; border-radius: 6px; font-size: 12.5px; background: #0f172a; color: #f8fafc; outline: none; transition: border-color 0.15s; }
  .va-field input:focus { border-color: #fbbf24; }
  .va-radio-group { display: flex; align-items: center; gap: 12px; height: 33px; padding: 0 4px; }
  .va-radio-opt { display: inline-flex; align-items: center; gap: 5px; font-size: 12.5px; color: #f8fafc; cursor: pointer; }
  .va-radio-opt input[type="radio"] { accent-color: #fbbf24; cursor: pointer; margin: 0; }
  .va-btn { height: 33px; padding: 0 22px; background: linear-gradient(90deg, #f59e0b, #d97706); color: #0f172a; border: none; border-radius: 6px; font-size: 12.5px; font-weight: 800; cursor: pointer; letter-spacing: 0.3px; }
  .va-btn:hover { background: linear-gradient(90deg, #fbbf24, #f59e0b); }
</style>
<div class="va-card">
  <div class="va-title">Vedic Astrology Calculator</div>
  <div class="va-row">
    <div class="va-field">
      <label>DOB (dd-mm-yyyy)</label>
      <input id="va_dob" type="text" placeholder="02-08-1969" style="width:150px;" value="02-08-1969">
    </div>
    <div class="va-field">
      <label>Time-24H (xx:xx:xx)</label>
      <input id="va_time" type="text" placeholder="06:05:00" style="width:150px;" value="06:05:00">
    </div>
  </div>
  <div class="va-row">
    <div class="va-field">
      <label>Lat(N)</label>
      <input id="va_lat_n" type="number" step="0.0001" placeholder="18.67" style="width:150px;" value="18.67">
    </div>
    <div class="va-field">
      <label>Long(E)</label>
      <input id="va_lon_e" type="number" step="0.0001" placeholder="83.93" style="width:150px;" value="83.93">
    </div>
  </div>
  <div class="va-row">
    <div class="va-field">
      <label>Transit (dd-mm-yyyy)</label>
      <input id="va_tr_date" type="text" placeholder="blank = today" style="width:150px;" value="">
    </div>
    <div class="va-field">
      <label>Time (24H)</label>
      <input id="va_tr_time" type="text" placeholder="blank = now IST" style="width:150px;" value="">
    </div>
  </div>
  <div class="va-row">
    <div class="va-field">
      <label>Show</label>
      <div class="va-radio-group">
        <label class="va-radio-opt"><input type="radio" name="va_show" value="all" checked> All</label>
        <label class="va-radio-opt"><input type="radio" name="va_show" value="transit_dasa"> Transit+Dasa</label>
      </div>
    </div>
    <div class="va-field">
      <label>Add (max 3: D2, D24...)</label>
      <input id="va_add" type="text" placeholder="D2, D10, D24" style="width:190px;" value="">
    </div>
    <button class="va-btn" type="button" onclick="window.vaSubmit()">Submit</button>
  </div>
</div>
<script>
window.vaSubmit = function() {
  const showEl = document.querySelector('input[name="va_show"]:checked');
  const payload = {
    dob: document.getElementById("va_dob").value,
    time: document.getElementById("va_time").value,
    lat_n: document.getElementById("va_lat_n").value,
    lon_e: document.getElementById("va_lon_e").value,
    transit_date: document.getElementById("va_tr_date").value,
    transit_time: document.getElementById("va_tr_time").value,
    show_mode: showEl ? showEl.value : "all",
    add_charts: document.getElementById("va_add").value
  };
  if (window.google && google.colab && google.colab.kernel) {
    google.colab.kernel.invokeFunction("astro.submit", [payload], {});
  }
};

function vaSetStatus(btn, msg) {
  const wrap = btn ? btn.closest(".va-report-wrap") : document.querySelector(".va-report-wrap");
  const statusEl = wrap ? wrap.querySelector(".va-copy-status") : null;
  if (statusEl) {
    statusEl.textContent = msg;
    setTimeout(() => { statusEl.textContent = ""; }, 2500);
  }
}

function vaBuildPdfDocHtml(card) {
  const clone = card.cloneNode(true);
  clone.querySelectorAll("style, script").forEach(n => n.remove());
  return `<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Vedic Astrology Report</title>
  <style>
    @page { size: A4 portrait; margin: 12mm; }
    body { font-family: 'Segoe UI', Arial, sans-serif; color: #0f172a; background: #fff; margin: 0; padding: 0; }
    .va-print-bar { display: flex; justify-content: flex-end; gap: 8px; margin-bottom: 12px; }
    .va-print-btn { padding: 7px 16px; background: #0f172a; color: #fbbf24; border: none; border-radius: 6px; font-weight: 700; cursor: pointer; }
    table { page-break-inside: auto; }
    tr { page-break-inside: avoid; page-break-after: auto; }
    @media print { .va-print-bar { display: none; } }
  </style>
</head>
<body>
  <div class="va-print-bar">
    <button class="va-print-btn" onclick="window.print()">Print / Save as PDF</button>
  </div>
  ${clone.outerHTML}
</body>
</html>`;
}

window.vaOpenPdfType = function(btn) {
  const wrap = btn ? btn.closest(".va-report-wrap") : document.querySelector(".va-report-wrap");
  const card = wrap ? wrap.querySelector(".va-report-card") : null;
  if (!card) return;

  const docHtml = vaBuildPdfDocHtml(card);
  const win = window.open("", "_blank");
  if (win && win.document) {
    win.document.open();
    win.document.write(docHtml);
    win.document.close();
    win.focus();
    setTimeout(() => { try { win.print(); } catch (e) {} }, 250);
    vaSetStatus(btn, "PDF print view opened!");
    return;
  }

  const iframe = document.createElement("iframe");
  iframe.style.position = "fixed";
  iframe.style.right = "0";
  iframe.style.bottom = "0";
  iframe.style.width = "0";
  iframe.style.height = "0";
  iframe.style.border = "0";
  document.body.appendChild(iframe);
  const idoc = iframe.contentWindow && iframe.contentWindow.document;
  if (idoc) {
    idoc.open();
    idoc.write(docHtml);
    idoc.close();
    iframe.contentWindow.focus();
    iframe.contentWindow.print();
    vaSetStatus(btn, "Print dialog opened!");
  } else {
    vaSetStatus(btn, "Popup blocked — allow popups for PDF");
  }
  setTimeout(() => { if (iframe.parentNode) iframe.parentNode.removeChild(iframe); }, 3000);
};

window.vaCopyReport = function(btn) {
  const wrap = btn ? btn.closest(".va-report-wrap") : document.querySelector(".va-report-wrap");
  const card = wrap ? wrap.querySelector(".va-report-card") : null;
  if (!card) return;

  const clone = card.cloneNode(true);
  clone.querySelectorAll("style, script").forEach(n => n.remove());

  const htmlPayload = `<div style="font-family:'Segoe UI',Arial,sans-serif;color:#0f172a;">${clone.outerHTML}</div>`;
  const plainPayload = clone.innerText.replace(/\\n{3,}/g, "\\n\\n").trim();

  const fallbackCopy = () => {
    const holder = document.createElement("div");
    holder.innerHTML = htmlPayload;
    holder.style.position = "fixed";
    holder.style.left = "-9999px";
    holder.style.top = "0";
    document.body.appendChild(holder);

    const range = document.createRange();
    range.selectNodeContents(holder);
    const sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);

    let ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }

    sel.removeAllRanges();
    document.body.removeChild(holder);
    vaSetStatus(btn, ok ? "Copied!" : "Copy failed");
  };

  if (navigator.clipboard && window.ClipboardItem) {
    const item = new ClipboardItem({
      "text/html": new Blob([htmlPayload], { type: "text/html" }),
      "text/plain": new Blob([plainPayload], { type: "text/plain" })
    });
    navigator.clipboard.write([item])
      .then(() => vaSetStatus(btn, "Copied!"))
      .catch(fallbackCopy);
  } else {
    fallbackCopy();
  }
};
</script>
"""

display(HTML(ui_html))
display(out_area)
