"""Sonda da 2.0: usa LOGOS-teste.exe --maos e escreve um relatório curto. Uso: python sonda.py <parte>"""
import json, subprocess, sys, time, os, pathlib
AQUI = pathlib.Path(__file__).parent
p = subprocess.Popen([str(AQUI / "LOGOS-teste.exe"), "--maos"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
n = 0
def pedir(op, **d):
    global n
    n += 1
    t = time.time()
    p.stdin.write(json.dumps({"id": n, "op": op, **d}) + "\n"); p.stdin.flush()
    while True:
        l = p.stdout.readline()
        if not l: raise SystemExit("a sonda parou")
        r = json.loads(l)
        if r.get("id") == n:
            r["ms"] = round((time.time() - t) * 1000)
            return r
def janela(parte):
    return next((j for j in pedir("janelas")["r"] if parte in j["programa"].lower() and not j["protegida"]), None)
def mostrar(itens, m=150):
    for i in itens[:m]:
        extra = "".join(f" {k}={i[k]!r}" for k in ("valor", "id", "marcado", "desligado") if k in i)
        print(f"[{i['n']}] {i['tipo']} {i['nome'][:90]!r} pode={i['pode']} ({i['x']},{i['y']},{i['l']},{i['a']}){extra[:140]}")
def arvore(parte, filtro="", m=150):
    j = janela(parte)
    if not j: return print("sem janela de", parte)
    a = pedir("arvore", h=j["h"], max=1500, filtro=filtro)
    if "erro" in a: return print(a)
    r = a["r"]; print(j["programa"], j["titulo"], "total", r["total"], "itens", len(r["itens"]), "ms", r["ms"], "cortado", r["cortado"])
    mostrar(r["itens"], m); return j, r["itens"]
if __name__ == "__main__":
    parte = sys.argv[1]
    if parte == "basico":
        print(pedir("oi", pid=0)); js = pedir("janelas"); print(js["ms"], [(j["programa"], j["titulo"][:40], j["minimizada"], j["protegida"]) for j in js["r"]])
        pr = pedir("programas"); print("programas", len(pr["r"]), pr["ms"], "ms"); print([x["nome"] for x in pr["r"]][:200])
        print("midia", pedir("midia")); print("volume", pedir("volume"))
        sp = next((x for x in pr["r"] if x["nome"] == "Spotify"), None)
        if sp: print(pedir("icone", programa=sp["id"], lado=48, arquivo=str(AQUI / "icone.bruto")))
    elif parte == "arvore": arvore(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "", 220)
    elif parte == "texto":
        j = janela(sys.argv[2]); r = pedir("texto", h=j["h"], max=4000); print(r["ms"], len(r.get("r", {}).get("texto", "")), str(r)[:1500])
    elif parte == "foto":
        j = janela(sys.argv[2]); print(pedir("foto", h=j["h"], arquivo=str(AQUI / "foto.bruto")))
    elif parte == "spotify":
        v = pedir("volume")["r"]; print("volume antes", v); pedir("volume", mudo=True)
        os.startfile("spotify:search:" + __import__("urllib.parse").parse.quote(sys.argv[2]))
        for _ in range(40):
            time.sleep(1); j = janela("spotify")
            if j: break
        time.sleep(6); arvore("spotify", "", 200); print("midia", pedir("midia"))
    elif parte == "acionar":
        j = janela(sys.argv[2]); a = pedir("arvore", h=j["h"], max=1500)["r"]["itens"]; i = int(sys.argv[3])
        print(a[i]); print(pedir("agir", h=j["h"], n=i, fazer="acionar")); time.sleep(3); print("midia", pedir("midia"))
    elif parte == "op":
        print(json.dumps(pedir(sys.argv[2], **json.loads(sys.argv[3] if len(sys.argv) > 3 else "{}")), ensure_ascii=False)[:3000])
    p.stdin.close()
