"""
data-pipeline/normalize.py
Reconciles district name variants across PBS Census 2023, PBS Agricultural Census 2024-25,
and MNFSR Crops Area & Production 2024-25 against canonical district IDs.
Provides deterministic unit conversions while preserving original values and units.
"""
import re

HECTARE_TO_ACRE = 2.47105

# Canonical alias map (lowercased alphanumeric/space key -> canonical district_id)
DISTRICT_ALIASES: dict[str, str] = {
    # Punjab variants
    "rahimyarkhan": "rahim-yar-khan",
    "rahimyar khan": "rahim-yar-khan",
    "r y khan": "rahim-yar-khan",
    "r.y. khan": "rahim-yar-khan",
    "d g khan": "dera-ghazi-khan",
    "d.g. khan": "dera-ghazi-khan",
    "dg khan": "dera-ghazi-khan",
    "m b din": "mandi-bahauddin",
    "m.b. din": "mandi-bahauddin",
    "mandi baha ud din": "mandi-bahauddin",
    "t t singh": "toba-tek-singh",
    "t.t. singh": "toba-tek-singh",
    "toba tek singh": "toba-tek-singh",
    "nankana": "nankana-sahib",
    "nankana sahib": "nankana-sahib",
    "muzaffar garh": "muzaffargarh",
    "m garh": "muzaffargarh",
    "m. garh": "muzaffargarh",
    "bahawal nagar": "bahawalnagar",
    "bahawal pur": "bahawalpur",
    "muree": "rawalpindi",  # Newly split Murree rolled to Rawalpindi only if not in Census 2023
    "sheikhupura": "sheikhupura",
    # Sindh variants
    "n feroze": "naushahro-feroze",
    "n. feroze": "naushahro-feroze",
    "naushero feroze": "naushahro-feroze",
    "naushahro feroze": "naushahro-feroze",
    "shaheed benazir abad": "shaheed-benazirabad",
    "s benazir abad": "shaheed-benazirabad",
    "s. benazir abad": "shaheed-benazirabad",
    "nawabshah": "shaheed-benazirabad",
    "kambar shahdat kot": "kambar-shahdad-kot",
    "kamber shahdadkot": "kambar-shahdad-kot",
    "qambar shahdadkot": "kambar-shahdad-kot",
    "kambar shahdadkot": "kambar-shahdad-kot",
    "tando ahyar": "tando-allahyar",
    "tando allahyar": "tando-allahyar",
    "tando allah yar": "tando-allahyar",
    "t m khan": "tando-muhammad-khan",
    "t.m. khan": "tando-muhammad-khan",
    "t.m.khan": "tando-muhammad-khan",
    "t m.khan": "tando-muhammad-khan",
    "tando m khan": "tando-muhammad-khan",
    "tando mohammad khan": "tando-muhammad-khan",
    "mirpurkhas": "mirpur-khas",
    "mirpur khas": "mirpur-khas",
    "umerkot": "umer-kot",
    "umer kot": "umer-kot",
    "umarkot": "umer-kot",
    "sajawal": "sujawal",
    "sujawal": "sujawal",
    "karachi": "karachi-east",  # MNFSR sometimes lists single 'Karachi' row
    "malir": "malir",
    # KP variants
    "charsada": "charsadda",
    "charsadda": "charsadda",
    "d i khan": "dera-ismail-khan",
    "d.i. khan": "dera-ismail-khan",
    "d.ikhan": "dera-ismail-khan",
    "di khan": "dera-ismail-khan",
    "bajour": "bajaur",
    "bajaur": "bajaur",
    "muhmand": "mohmand",
    "mohmand": "mohmand",
    "oriakzai": "orakzai",
    "orakzai": "orakzai",
    "n waziristan": "north-waziristan",
    "n. waziristan": "north-waziristan",
    "s waziristan": "south-waziristan",
    "s. waziristan": "south-waziristan",
    "dir lower": "lower-dir",
    "lower dir": "lower-dir",
    "dir upper": "upper-dir",
    "upper dir": "upper-dir",
    "chitral lower": "lower-chitral",
    "lower chitral": "lower-chitral",
    "chitral upper": "upper-chitral",
    "upper chitral": "upper-chitral",
    "kohistan lower": "lower-kohistan",
    "lower kohistan": "lower-kohistan",
    "kohistan upper": "upper-kohistan",
    "upper kohistan": "upper-kohistan",
    "kolai palas": "kolai-palas-kohistan",
    "kolai pallas": "kolai-palas-kohistan",
    "kolai palas kohistan": "kolai-palas-kohistan",
    "tor ghar": "torghar",
    "torghar": "torghar",
    "torgar": "torghar",
    "sawabi": "swabi",
    "bunir": "buner",
    "shangla": "shangla",
    "battagram": "battagram",
    "batagram": "battagram",
    "lakki marwat": "lakki-marwat",
    "l marwat": "lakki-marwat",
    "malakand protected area": "malakand",
    "malakand": "malakand",
    # Balochistan variants
    "k abdullah": "killa-abdullah",
    "k. abdullah": "killa-abdullah",
    "qilla abdullah": "killa-abdullah",
    "killa abdullah": "killa-abdullah",
    "k saifullah": "killa-saifullah",
    "k. saifullah": "killa-saifullah",
    "qilla saifullah": "killa-saifullah",
    "killa saifullah": "killa-saifullah",
    "jaffarabad": "jafarabad",
    "jafarabad": "jafarabad",
    "jafferabad": "jafarabad",
    "nasirabad": "nasirabad",
    "naseerabad": "nasirabad",
    "turbat": "kech",
    "kech turbat": "kech",
    "kech": "kech",
    "lasbella": "lasbela",
    "lasbela": "lasbela",
    "d bugti": "dera-bugti",
    "d. bugti": "dera-bugti",
    "dera bugti": "dera-bugti",
    "dera bughti": "dera-bugti",
    "jhal magsi": "jhal-magsi",
    "sohbatpur": "sohbatpur",
    "sohbat pur": "sohbatpur",
    "sherani": "sherani",
    "shirani": "sherani",
    "musakhel": "musakhel",
    "musa khel": "musakhel",
    "musa khail": "musakhel",
    "nushki": "nushki",
    "noshki": "nushki",
    "panjgoor": "panjgur",
    "panjgur": "panjgur",
    "gwadar": "gwadar",
    "gawadar": "gwadar",
    "chaghi": "chagai",
    "chagai": "chagai",
    "shaheed sikandarabad": "surab",
    "surab": "surab",
    "sohrab": "surab",
    "kachhi": "kachhi",
    "bolan": "kachhi",
    "kachhi bolan": "kachhi",
    "hub": "hub",
    "chaman": "chaman",
    "usta muhammad": "usta-muhammad",
    # ICT
    "islamabad": "islamabad",
}


def slugify(raw: str) -> str:
    s = re.sub(r"\bDISTRICT\b", "", raw, flags=re.I)
    s = re.sub(r"[^a-zA-Z0-9]+", " ", s).strip().lower()
    if s in DISTRICT_ALIASES:
        return DISTRICT_ALIASES[s]
    return re.sub(r"\s+", "-", s)


def resolve_district_id(raw: str, valid_ids: set[str]) -> str | None:
    cleaned = re.sub(r"\bDISTRICT\b", "", raw, flags=re.I)
    key = re.sub(r"[^a-zA-Z0-9.]+", " ", cleaned).strip().lower()
    if key in DISTRICT_ALIASES and DISTRICT_ALIASES[key] in valid_ids:
        return DISTRICT_ALIASES[key]
    key_nodot = key.replace(".", " ")
    key_nodot = re.sub(r"\s+", " ", key_nodot).strip()
    if key_nodot in DISTRICT_ALIASES and DISTRICT_ALIASES[key_nodot] in valid_ids:
        return DISTRICT_ALIASES[key_nodot]
    cand = re.sub(r"[^a-z0-9]+", "-", key_nodot).strip("-")
    if cand in valid_ids:
        return cand
    return None


def hectares_to_acres(ha: float) -> float:
    return round(ha * HECTARE_TO_ACRE, 1)
