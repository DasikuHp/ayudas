"""Descarga de la BDNS (fuente oficial) las convocatorias que puede pedir una persona, un autónomo o una pyme.

Uso: python recoge.py [dias]     Solo biblioteca estándar. Guarda en datos/bruto.jsonl (una por línea) y es incremental:
lo ya descargado no se repite, salvo lo registrado en los últimos REVISA días y lo que sigue abierto y no se ha
mirado en ese tiempo, porque puede cambiar.
"""
import concurrent.futures as cf, datetime as dt, html, json, os, re, sys, threading, time, urllib.parse, urllib.request

API = "https://www.infosubvenciones.es/bdnstrans/api/"
AQUI = os.path.dirname(os.path.abspath(__file__))
BRUTO = os.path.join(AQUI, "datos", "bruto.jsonl")
BENEFICIARIOS = {1: "persona", 3: "negocio"}
HILOS, PAGINA, REVISA = 5, 200, 7
DIAS = 365  # hay ayudas abiertas casi un año entero; mirando solo lo reciente se pierden


def pide(ruta, **q):
    url = API + ruta + "?" + urllib.parse.urlencode({"vpd": "GE", **q})
    for intento in range(4):
        try:
            r = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "buscador-ayudas/0.1"})
            with urllib.request.urlopen(r, timeout=40) as f:
                return json.load(f)
        except Exception as e:
            fallo = e
            time.sleep(2 ** intento)
    raise RuntimeError(f"{ruta} {q}: {fallo}")


def lista(desde, hasta):
    """numeroConvocatoria -> {fecha de registro}. Pagina hasta el final o falla: nunca devuelve una lista a medias."""
    vistos = {}
    for b in BENEFICIARIOS:
        pag = 0
        while True:
            d = pide("convocatorias/busqueda", page=pag, pageSize=PAGINA, tiposBeneficiario=b, order="fechaRecepcion",
                     direccion="desc", fechaDesde=desde.strftime("%d/%m/%Y"), fechaHasta=hasta.strftime("%d/%m/%Y"))
            for x in d["content"]:
                vistos[x["numeroConvocatoria"]] = x["fechaRecepcion"]
            pag += 1
            if d["last"] or not d["content"]:
                break
    return vistos


def texto(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def resume(d):
    o = d.get("organo") or {}
    return {
        "id": d["codigoBDNS"], "nombre": d.get("descripcion") or "", "nivel": o.get("nivel1"), "organo": o.get("nivel2"),
        "unidad": o.get("nivel3"), "tipo": (d.get("tipoConvocatoria") or "").strip(), "total": d.get("presupuestoTotal"),
        "para": [x["descripcion"].strip() for x in d.get("tiposBeneficiarios") or []],
        "sectores": [x["descripcion"] for x in d.get("sectores") or []],
        "regiones": [x["descripcion"] for x in d.get("regiones") or []], "fin": d.get("descripcionFinalidad"),
        "instrumentos": [x["descripcion"].strip() for x in d.get("instrumentos") or []],
        "bases": d.get("urlBasesReguladoras"), "sede": d.get("sedeElectronica"), "registro": d.get("fechaRecepcion"),
        "desde": d.get("fechaInicioSolicitud"), "hasta": d.get("fechaFinSolicitud"), "abierto": d.get("abierto"),
        "txtDesde": d.get("textInicio"), "txtHasta": d.get("textFin"),
        # El anuncio del boletín es lo que vale; las fechas de la ficha a veces lo contradicen (ver prepara.py).
        "anuncios": [{"pub": a.get("datPublicacion"), "url": a.get("url"), "txt": texto(a.get("texto"))} for a in d.get("anuncios") or []],
        "docs": len(d.get("documentos") or []),
    }


def main(dias):
    hoy = dt.date.today()
    tengo = {}
    if os.path.exists(BRUTO):
        with open(BRUTO, encoding="utf-8") as f:
            for l in f:
                x = json.loads(l)
                x.setdefault("visto", hoy.isoformat())
                tengo[x["id"]] = x
    todas = lista(hoy - dt.timedelta(days=dias), hoy)
    revisa = (hoy - dt.timedelta(days=REVISA)).isoformat()
    faltan = {n for n, f in todas.items() if n not in tengo or f >= revisa or "anuncios" not in tengo[n]}
    # Las que pueden seguir vivas se vuelven a mirar cada semana: los plazos se amplían, las convocatorias se anulan y
    # el anuncio puede salir en el boletín días después del registro.
    reciente = (hoy - dt.timedelta(days=60)).isoformat()
    faltan |= {n for n, x in tengo.items() if x["visto"] < revisa and
               ((x["hasta"] or "") >= hoy.isoformat() or not x["hasta"] and (x["registro"] or "") >= reciente)}
    print(f"{len(todas)} convocatorias en {dias} días; {len(faltan)} por descargar", flush=True)
    cerrojo, fallos, hechas = threading.Lock(), [], 0
    with open(BRUTO, "a", encoding="utf-8") as f, cf.ThreadPoolExecutor(HILOS) as ex:
        tareas = {ex.submit(pide, "convocatorias", numConv=n): n for n in faltan}
        for t in cf.as_completed(tareas):
            try:
                x = {**resume(t.result()), "visto": hoy.isoformat()}
            except Exception as e:
                fallos.append((tareas[t], str(e)[:120]))
                continue
            with cerrojo:
                tengo[x["id"]] = x
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
                f.flush()
                hechas += 1
                if hechas % 250 == 0:
                    print(hechas, "/", len(faltan), flush=True)
    tmp = BRUTO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for x in sorted(tengo.values(), key=lambda x: int(x["id"])):
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    os.replace(tmp, BRUTO)
    print(f"listo: {len(tengo)} guardadas, {len(fallos)} fallos", fallos[:5])
    # Un fallo suelto se recupera en la siguiente pasada; muchos significan que la fuente está caída o ha cambiado.
    return 1 if len(fallos) > max(20, len(faltan) * 0.05) else 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else DIAS))
