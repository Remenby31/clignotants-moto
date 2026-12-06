"""Recherche de pièces JLCPCB (API publique du catalogue d'assemblage). Usage : python3 jlc.py "mots clés" [...]"""
import json, sys, urllib.request
def search(kw, n=5):
    req = urllib.request.Request("https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList",
        data=json.dumps({"keyword": kw, "currentPage": 1, "pageSize": 20}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    lst = json.load(urllib.request.urlopen(req, timeout=30))["data"]["componentPageInfo"]["list"] or []
    lst.sort(key=lambda c: (c.get("componentLibraryType") != "base", -(c.get("stockCount") or 0)))
    return lst[:n]
if __name__ == "__main__":
    for kw in sys.argv[1:]:
        print("==", kw)
        for c in search(kw):
            print(f"  {c.get('componentCode'):>10} {c.get('componentLibraryType'):6} stock {c.get('stockCount'):>8}  "
                  f"{c.get('componentModelEn')}  [{c.get('componentSpecificationEn')}]  {(c.get('describe') or '')[:70]}")
