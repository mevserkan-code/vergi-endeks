import datetime, os, ssl, urllib.error, urllib.request

anahtar = os.environ.get("EVDS_API_KEY", "").strip()
ctx = ssl.create_default_context()
ctx.options |= 0x4
bugun = datetime.date.today()
kok = "https://evds3.tcmb.gov.tr/igmevdsms-dis/"
denemeler = {
    "dolar": f"series=TP.DK.USD.S&startDate=01-12-2026&endDate=20-12-2026&type=json",
    "ufe_kisa": f"series=TP.TUFE1YI.T1&startDate=01-01-2026&endDate=01-11-2026&type=json",
    "ufe_bugun": f"series=TP.TUFE1YI.T1&startDate=01-01-2025&endDate={bugun:%d-%m-%Y}&type=json",
}
for ad, sorgu in denemeler.items():
    istek = urllib.request.Request(kok + sorgu, headers={"key": anahtar, "User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(istek, context=ctx, timeout=60) as r:
            print(ad, r.status, r.read()[:200])
    except urllib.error.HTTPError as h:
        print(ad, h.code, h.read()[:200])
print("anahtar 10 karakterlik harf-rakam mi:", len(anahtar) == 10 and anahtar.isalnum())
