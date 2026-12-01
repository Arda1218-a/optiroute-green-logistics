# -*- coding: utf-8 -*-
"""
NGA Pub. 150 (World Port Index, 24th Ed.) PDF'sinden dünya limanlarını
saf Python (harici kütüphane gerektirmeden zlib + TJ ayrıştırıcı) ile çıkarır
ve data/world_ports_pub150.json dosyasına yazar.
"""

import json
import os
import re
import zlib

DEFAULT_PDF_PATH = (
    r"C:\Users\LENOVO\.gemini\antigravity\brain\3d58de17-a11a-4d6c-bee3-658932f9843a"
    r"\.user_uploaded\media_1796118711596_cac54990.pdf"
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_ALL_PATH = os.path.join(BASE_DIR, "data", "world_ports_pub150.json")

COUNTRY_NAMES = {
    "AE": "BAE", "AR": "Arjantin", "AU": "Avustralya", "BE": "Belçika",
    "BG": "Bulgaristan", "BR": "Brezilya", "CA": "Kanada", "CL": "Şili",
    "CN": "Çin", "CO": "Kolombiya", "CY": "Kıbrıs", "DE": "Almanya",
    "DJ": "Cibuti", "DK": "Danimarka", "DZ": "Cezayir", "EC": "Ekvador",
    "EG": "Mısır", "ES": "İspanya", "FI": "Finlandiya", "FR": "Fransa",
    "GB": "İngiltere", "GE": "Gürcistan", "GH": "Gana", "GR": "Yunanistan",
    "HK": "Hong Kong", "HR": "Hırvatistan", "ID": "Endonezya", "IE": "İrlanda",
    "IL": "İsrail", "IN": "Hindistan", "IQ": "Irak", "IR": "İran",
    "IT": "İtalya", "JM": "Jamaika", "JP": "Japonya", "KE": "Kenya",
    "KR": "Güney Kore", "KW": "Kuveyt", "LB": "Lübnan", "LK": "Sri Lanka",
    "LY": "Libya", "MA": "Fas", "MX": "Meksika", "MY": "Malezya",
    "NG": "Nijerya", "NL": "Hollanda", "NO": "Norveç", "NZ": "Yeni Zelanda",
    "OM": "Umman", "PA": "Panama", "PE": "Peru", "PH": "Filipinler",
    "PK": "Pakistan", "PL": "Polonya", "PT": "Portekiz", "QA": "Katar",
    "RO": "Romanya", "RU": "Rusya", "SA": "Suudi Arabistan", "SE": "İsveç",
    "SG": "Singapur", "SI": "Slovenya", "SN": "Senegal", "SY": "Suriye",
    "TH": "Tayland", "TN": "Tunus", "TR": "Türkiye", "TW": "Tayvan",
    "TZ": "Tanzanya", "UA": "Ukrayna", "US": "ABD", "UY": "Uruguay",
    "VE": "Venezuela", "VN": "Vietnam", "YE": "Yemen", "ZA": "Güney Afrika"
}

PORT_ROW_RE = re.compile(
    r"^(?P<index>\d{3,5})\s+"
    r"(?P<name>.+?)\s+"
    r"(?P<country>[A-Z]{2})\s+"
    r"(?P<lat>\d{4}[NS])\s+"
    r"(?P<lng>\d{5}[EW])\s+"
    r"(?P<rest>.*)$"
)


def _pdf_unescape(s: str) -> str:
    return (
        s.replace(r"\(", "(")
        .replace(r"\)", ")")
        .replace(r"\\", "\\")
    )


def _dms_to_decimal(coord: str, is_lon: bool = False) -> float:
    hemi = coord[-1]
    digits = coord[:-1]
    deg_len = 3 if is_lon else 2
    deg = int(digits[:deg_len])
    minutes = int(digits[deg_len:])
    val = round(deg + minutes / 60.0, 4)
    if hemi in ("S", "W"):
        val = -val
    return val


def _extract_lines_from_stream(dec_text: str) -> list[str]:
    lines = []
    # Hem [...]TJ hem de tek satır (...)Tj içeriklerini yakala
    for m in re.finditer(r"\[(.*?)\]\s*TJ", dec_text, re.S):
        arr = m.group(1)
        tokens = []
        pos = 0
        n = len(arr)
        while pos < n:
            ch = arr[pos]
            if ch == "(":
                pos += 1
                buf = []
                depth = 1
                while pos < n and depth > 0:
                    c = arr[pos]
                    if c == "\\" and pos + 1 < n:
                        buf.append(arr[pos:pos + 2])
                        pos += 2
                        continue
                    if c == "(":
                        depth += 1
                    elif c == ")":
                        depth -= 1
                        if depth == 0:
                            pos += 1
                            break
                    buf.append(c)
                    pos += 1
                tokens.append(_pdf_unescape("".join(buf)))
            elif ch in "-0123456789.":
                num_m = re.match(r"-?\d+(?:\.\d+)?", arr[pos:])
                if num_m:
                    val = float(num_m.group(0))
                    if val < -200:
                        tokens.append("  ")
                    pos += len(num_m.group(0))
                else:
                    pos += 1
            else:
                pos += 1
        line = " ".join("".join(tokens).split())
        if line:
            lines.append(line)
    return lines


def extract_ports(pdf_path: str = DEFAULT_PDF_PATH) -> list[dict]:
    with open(pdf_path, "rb") as f:
        raw = f.read()

    streams = re.findall(b"stream\r?\n(.*?)\r?\nendstream", raw, re.S)
    ports = []
    seen_ids = set()

    for s in streams:
        try:
            dec = zlib.decompress(s).decode("latin1", errors="replace")
        except Exception:
            continue

        if "TJ" not in dec:
            continue

        for line in _extract_lines_from_stream(dec):
            m = PORT_ROW_RE.match(line)
            if not m:
                continue

            idx = m.group("index").strip()
            if idx in seen_ids:
                continue

            name_raw = m.group("name").strip()
            country = m.group("country").strip()
            lat_str = m.group("lat").strip()
            lng_str = m.group("lng").strip()
            rest_tokens = m.group("rest").split()

            # Harbor size genelde rest[2] civarında tek harf L/M/S/V olur
            harbor_size = "U"
            for tok in rest_tokens[:5]:
                if tok in ("L", "M", "S", "V"):
                    harbor_size = tok
                    break

            seen_ids.add(idx)
            ports.append({
                "id": f"wpi_{idx}",
                "wpi_index": idx,
                "name": name_raw.title(),
                "country_code": country,
                "country": COUNTRY_NAMES.get(country, country),
                "lat": _dms_to_decimal(lat_str, is_lon=False),
                "lng": _dms_to_decimal(lng_str, is_lon=True),
                "size": harbor_size,
                "type": "port",
                "source": "NGA Pub. 150 (2015)"
            })

    return ports


def main():
    if not os.path.exists(DEFAULT_PDF_PATH):
        print(f"PDF bulunamadı: {DEFAULT_PDF_PATH}")
        return

    ports = extract_ports(DEFAULT_PDF_PATH)
    os.makedirs(os.path.dirname(OUTPUT_ALL_PATH), exist_ok=True)
    with open(OUTPUT_ALL_PATH, "w", encoding="utf-8") as f:
        json.dump(ports, f, ensure_ascii=False, indent=2)

    size_counts = {}
    for p in ports:
        size_counts[p["size"]] = size_counts.get(p["size"], 0) + 1

    tr_ports = [p for p in ports if p["country_code"] == "TR"]
    print(f"Toplam çıkarılan liman: {len(ports)}")
    print(f"Boyut dağılımı (L=Büyük, M=Orta, S=Küçük, V=Çok Küçük): {size_counts}")
    print(f"Türkiye liman sayısı: {len(tr_ports)}")
    print("Örnek Türkiye limanları:", [(p["name"], p["lat"], p["lng"], p["size"]) for p in tr_ports[:8]])
    print(f"Kaydedildi: {OUTPUT_ALL_PATH}")


if __name__ == "__main__":
    main()
