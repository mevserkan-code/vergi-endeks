"""EVDS'den Yİ-ÜFE (2003=100) çeker, data.json'u günceller. Anahtar: EVDS_API_KEY ortam değişkeni."""
import datetime, json, os, ssl, sys, urllib.error, urllib.request

SERI = "TP.YURTICIUFE.BE36"
DOSYA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")

def cek(anahtar):
    bugun = datetime.date.today()
    url = (f"https://evds3.tcmb.gov.tr/igmevdsms-dis/series={SERI}"
           f"&startDate=01-01-{bugun.year - 1}&endDate={bugun:%d-%m-%Y}&type=json")
    ctx = ssl.create_default_context()
    ctx.options |= getattr(ssl, "OP_LEGACY_SERVER_CONNECT", 0x4)
    istek = urllib.request.Request(url, headers={"key": anahtar, "User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(istek, context=ctx, timeout=60) as r:
            return json.load(r)["items"]
    except urllib.error.HTTPError as h:
        sys.exit(f"EVDS {h.code}: {h.read().decode('utf-8', 'replace')[:600]}\nAdres: {url}")

def birlestir(veri, kayitlar):
    """Yeni ya da düzeltilmiş ayları ekler; değişen ayların listesini döner."""
    degisen = []
    gelen = {}
    for k in kayitlar:
        deger = k.get(SERI.replace(".", "_"))
        if deger in (None, ""):
            continue
        yil, ay = k["Tarih"].split("-")
        gelen[f"{yil}-{int(ay):02d}"] = round(float(deger), 2)
    if not gelen:
        raise ValueError("EVDS'den hiç değer gelmedi")
    for ay in sorted(gelen):
        onceki = [a for a in veri["yufe"] if a < ay]
        if onceki:
            oran = gelen[ay] / veri["yufe"][max(onceki)] - 1
            if not -0.10 < oran < 0.30:
                raise ValueError(f"{ay} değeri şüpheli: {gelen[ay]} (değişim %{oran * 100:.1f})")
        if veri["yufe"].get(ay) != gelen[ay]:
            veri["yufe"][ay] = gelen[ay]
            degisen.append(ay)
    veri["provisional"] = [a for a in veri.get("provisional", []) if a not in gelen]
    return degisen

if __name__ == "__main__":
    anahtar = os.environ.get("EVDS_API_KEY", "").strip()
    if not anahtar:
        sys.exit("EVDS_API_KEY tanımlı değil")
    with open(DOSYA, encoding="utf-8") as f:
        veri = json.load(f)
    degisen = birlestir(veri, cek(anahtar))
    if not degisen:
        print("Yeni veri yok")
        sys.exit(0)
    veri["updated"] = datetime.date.today().isoformat()
    with open(DOSYA, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)
    print("Güncellenen aylar:", ", ".join(degisen))
