"""Lee en el anuncio oficial hasta cuándo se puede pedir una ayuda y lo contrasta con la fecha de la ficha.

La ficha de la BDNS la rellena a mano cada organismo y a veces se equivoca: da por abiertas hasta 2027 ayudas cuyo anuncio
daba 15 días. Lo que vale es el anuncio. Los días se cuentan aquí solo para saber si la ficha es creíble; el resultado
de esa cuenta no se enseña nunca como fecha de cierre, porque depende de festivos locales que no se conocen.
"""
import datetime as dt, re, unicodedata


def llano(s):
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(c) != "Mn")


def fecha(s):
    try:
        return dt.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


# Castellano, catalán y gallego, ya sin tildes.
CIFRAS = {w: i + 1 for i, w in enumerate("un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis "
                                         "diecisiete dieciocho diecinueve veinte".split())}
CIFRAS |= {"una": 1, "veinticinco": 25, "treinta": 30, "cuarenta": 40, "cuarenta y cinco": 45, "sesenta": 60, "noventa": 90, "dues": 2, "cinc": 5,
           "deu": 10, "quinze": 15, "vint": 20, "trenta": 30, "dez": 10, "vinte": 20, "trinta": 30}
_u = "un dos tres cuatro cinco seis siete ocho nueve".split()
CIFRAS |= {f"{d}{u}": n + i + 1 for d, n in (("veinti", 20), ("treinta y ", 30), ("cuarenta y ", 40)) for i, u in enumerate(_u)}
MESES = {}
for _l in ("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
           "gener febrer marc abril maig juny juliol agost setembre octubre novembre desembre",
           "xaneiro febreiro marzo abril maio xuno xullo agosto setembro outubro novembro decembro"):
    MESES |= {m: i + 1 for i, m in enumerate(_l.split())}
MESES["setiembre"] = 9


def _o(xs):
    return "|".join(sorted(xs, key=len, reverse=True))


FECHA = r"(?:(\d{1,2})(?:º|o)? (?:de |d')?(%s)\b(?:,? (?:de |del )?(20\d\d))?|(\d{1,2})[/.-](\d{1,2})[/.-](20\d\d))" % _o(MESES)
HASTA = re.compile(r"\b(?:hasta|fins|ata|finaliz\w*|cierr\w*|acaba\w*|conclu\w*|termina\w*|al|y el|i el|antes del|vence|limite)\b[^.;]{0,60}?" + FECHA)
# Dónde se habla del plazo para pedirla…
CABEZA = re.compile(
    r"\b(?:plazo|periodo|termini|prazo|fecha limite)\b[^.;]{0,90}?\b(?:presenta\w*|solicit\w*|sol.?licit\w*|inscri\w*|admision|participa\w*|recepcion|entrega)"
    r"|\b(?:solicitudes|sol.?licituds|instancias|candidaturas|obras)\b[^.;]{0,60}?\b(?:se (?:podran )?presenta\w*|podran presentarse|es podran presentar)"
    r"[^.;]{0,60}?\b(?:plazo|termini|prazo|desde|hasta|durante)")
# …y no del de justificar, resolver o recurrir.
OTRO = re.compile(r"justifica|subsana|esmena|alegacion|al.?legacion|recurs|reposicion|resolver|resolucion y notif|notifica|renuncia|aceptacion|ejecucion de|pago")
PEDIR = re.compile(r"solicit|sol.?licit|inscri|obras|candidat")
DIAS = re.compile(r"(?<! y )\b(\d{1,3}|%s)\b ?(?:\([\w ]+\) ?)?(dias habiles|dias laborables|dias naturales|dies habils|dies naturals|dias|dies|mes(?:es)?|mesos)\b"
                  r"(?: habiles| naturales)?([^.;]{0,170})" % _o(CIFRAS))
PUBLICA = re.compile(r"public|extract|boletin|butlleti|diari|\bb\.? ?o|\bdog")
# Días que no cuentan desde que se publica, sino desde algo que le pasa a cada solicitante: no dicen cuándo cierra.
PROPIO = re.compile(r"nacimiento|adopcion|acogimiento|matrimonio|empadron|hecho causante|fallecimiento|contrat(?:o|acion)|factura|compra|alta en|matricul|finaliza|fin de|termina"
                    r"|obra|firma|notifica|concesion|resolucion defin|celebra|inicio de|sacrificio|recepcion|requerimiento|justific|pago|siniestro|danos")
AJENO = re.compile(r"^[^.;]{0,110}?\b(?:ofertas?|cada un[oa])\b|^[^.;]{0,60}?(\d{1,2} (?:de |d')(?:" + _o(MESES) + r")|notifica|finaliza\w* (?:de |del |la )|concesion|resolucion defin|celebra|inicio de la activ)")
TRAS_DIAS = re.compile(r"\w+ dias? (?:habil|natural)(?:es)? (?:siguiente|desde|despues|a partir)")
# Fechas que acompañan al plazo pero son de otra cosa: cuándo se hacen los proyectos, los gastos o los actos.
DE_OTRA_COSA = re.compile(r"proyecto|comien[cz]|inicie|de inicio|comprendid|obtenid|posterior|ejecut|realiz|gasto|actuacion|activid|periodo subvenc|curso|vigencia|periodo comprendido|estancia|finalizad[oa]s")
AMPLIA = re.compile(r"ampliacion del? (?:los )?plazo|ampliar el plazo|se amplia|prorrog")
# Se puede pedir también después: el plazo que se lea no dice cuándo cierra.
SIGUE = re.compile(r"\babiert[ao]\b[^.;]{0,40}?\b(?:durante|a lo largo de) todo")
VARIOS = re.compile(r"linea [\dab]|segund[oa] (?:plazo|periodo|convocatoria|procedimiento)|primer (?:plazo|periodo)|sucesiv|tramo|\bfases?\b|plazo ordinario|extraordinari|mes siguiente|se exceptua|\bexcepto\b|modalidad|trimestr|cada mes|mensual")


def cuenta(ini, n, u):
    """(primer cierre posible, último cierre posible) de «n unidades desde el día siguiente a ini»."""
    if "mes" in u:
        m = ini.month - 1 + n
        a, m = ini.year + m // 12, m % 12 + 1
        d = ini.day
        while True:
            try:
                f = dt.date(a, m, d)
                break
            except ValueError:
                d -= 1
        return f, f + dt.timedelta(4)
    natural = ini + dt.timedelta(n)
    if "natural" in u:
        return natural, natural + dt.timedelta(4)
    d, k = ini, n
    while k:
        d += dt.timedelta(1)
        k -= d.weekday() < 5
    # El margen cubre festivos. «Días» a secas son hábiles por ley, pero hay anuncios que los cuentan naturales.
    return (d if re.search("hab|lab", u) else natural), d + dt.timedelta(4 + n // 4)


def lee(txt, pub):
    """Plazos de solicitud que da un anuncio: [{"min", "max", "dice", "exacta", "varios"}]."""
    t, out, leido = llano(txt), [], 0
    for m in CABEZA.finditer(t):
        if m.start() < leido:
            continue
        cab = t[m.start():m.end() + 45]
        if OTRO.search(cab) and not PEDIR.search(cab):
            continue
        s = t[m.start():m.start() + 420]
        for corte in (r"(?<=[a-z)\d])\. ?(?=(?:primero|segundo|tercero|cuarto|quinto|sexto|septimo|octavo|noveno|decimo|otros)\b)",
                      r"\.[^.]*\b(?:justifica|subsana|resolver|recurso|reposicion|pago)"):
            c = re.search(corte, s)
            if c:
                s = s[:c.start()]
        s = re.sub(r"(\b(20\d\d)\b[^.;]{0,60}\d de [a-z]+) de(?:l mismo|l presente| ese(?: mismo)?|l citado) ano", r"\1 de \2", s)
        amplio = t[max(0, m.start() - 40):m.start() + 900]
        varios = bool(VARIOS.search(amplio) or re.search(r"^.{0,300}\ba\) .*\bb\) ", amplio) or len(re.findall(r"\bsi (?:la|el|las|los) ", amplio)) > 1)
        for g in DIAS.finditer(s):
            pb = PUBLICA.search(g[3])
            if not pb or PROPIO.search(g[3][:pb.start()]) or AJENO.search(g[3]) or OTRO.search(s[max(0, g.start() - 60):g.start()]):
                continue
            n = int(g[1]) if g[1].isdigit() else CIFRAS[g[1]]
            if pub and 0 < n < 400:
                a, b = cuenta(pub, n, g[2])
                if TRAS_DIAS.search(g[3]):
                    b += dt.timedelta(21)
                unidad = g[2].replace("dias", "días").replace("habiles", "hábiles").replace("dies habils", "días hábiles").replace("dies naturals", "días naturales")
                unidad = {"dies": "días", "mesos": "meses"}.get(unidad, unidad)
                out.append({"min": a, "max": b, "dice": f"{n} {unidad}", "exacta": False, "varios": varios, "trozo": s[max(0, g.start() - 70):g.end()][:260]})
        for g in HASTA.finditer(s):
            d, me, a, d2, m2, a2 = g.groups()
            antes = re.split(r"[.;]", s[:g.start()])[-1][-90:]
            tramo = re.search(r"([^.;]{0,50})\bentre (?:el|los dias)\b", antes)
            if g[0].startswith(("y el", "i el")) and tramo and not re.search(r"presenta|solicit|plazo", tramo[1]):
                continue  # «estancias entre el 1 de junio y el 31 de julio»
            if OTRO.search(antes) and not PEDIR.search(antes) or DE_OTRA_COSA.search(re.sub(r".*(?:solicitudes|sol.?licituds|instancias)\b", "", antes) + " " + g[0]):
                continue
            try:
                if d and not a:  # sin año: el primero que haya después de publicarse
                    if not pub:
                        continue
                    f = dt.date(pub.year, MESES[me], int(d))
                    f = f if f >= pub else dt.date(pub.year + 1, MESES[me], int(d))
                else:
                    f = dt.date(int(a), MESES[me], int(d)) if d else dt.date(int(a2), int(m2), int(d2))
            except ValueError:
                continue
            if pub and f < pub:  # nadie abre un plazo ya cerrado: es una errata de año o la fecha de otra cosa
                continue
            out.append({"min": f, "max": f, "dice": f.isoformat(), "exacta": bool(a or a2), "varios": varios or not (a or a2), "trozo": s[max(0, g.start() - 70):g.end()]})
        leido = m.start() + len(s)
    return out


def anunciado(anuncios, hoy=None):
    """Lo que dicen juntos todos los anuncios de una convocatoria, o None si no se entiende.

    {"min", "max", "dice", "pub", "exacta", "varios", "fechas", "amplia"}. Con varios plazos manda el último: nunca se da por cerrado algo que
    todavía tenga una línea abierta.
    """
    todo = []
    for a in anuncios or []:
        pub, t = fecha(a.get("pub")), llano(a.get("txt"))
        if pub and hoy and pub > hoy:  # errata: no se puede haber publicado mañana
            continue
        l = lee(a.get("txt"), pub)
        if l and SIGUE.search(t):
            return None
        if not l and AMPLIA.search(t[:1500]) and "plazo" in t:
            return None  # hay una ampliación que no se sabe leer
        todo += [{**x, "pub": pub.isoformat() if pub else None} for x in l]
    if not todo:
        return None
    u = max(todo, key=lambda x: (x["max"], x["exacta"]))
    return {**u, "min": max(x["min"] for x in todo), "varios": any(x["varios"] for x in todo) or len({x["dice"] for x in todo}) > 1,
            "fechas": {x["max"] for x in todo if x["exacta"]}, "amplia": any(AMPLIA.search(llano(a.get("txt"))[:1500]) for a in anuncios)}


def caducado(txt, ref, hoy):
    """«10 días hábiles desde la publicación» escrito en la ficha hace medio año: ya cerró aunque la ficha siga marcada como abierta."""
    m = DIAS.search(llano(txt))
    if not (m and ref) or m[3].strip() and not re.search(r"public|extract|boletin|bop|boe|inicio|apertura|convocatoria", m[3]):
        return False
    n = int(m[1]) if m[1].isdigit() else CIFRAS[m[1]]
    return 0 < n < 400 and cuenta(ref, n, m[2])[1] + dt.timedelta(45) < hoy  # entre el registro y el boletín pasan días


HOLGURA = dt.timedelta(7)
# Universidades y ayuntamientos no cuentan Navidad o agosto y su ficha lo recoge bien. Las fichas malas fallan por meses.
HOLGURA_FICHA = dt.timedelta(21)


def contrasta(ficha, an, hoy, escrita=False):
    """(hasta, estado forzado o None, aviso o None, contrastada) a partir de la fecha de la ficha y de lo anunciado.

    Ante dos fechas distintas manda la primera: equivocarse al alza hace perder la ayuda a quien se fía.
    escrita: el organismo escribió la fecha con palabras, además de en la casilla; entonces no es un relleno.
    """
    if not an and ficha and ficha >= hoy and (ficha.month, ficha.day) == (12, 31) and not escrita:
        # Muchos organismos ponen «31 de diciembre» por rellenar: entre las que se pueden comprobar, suele cerrar antes.
        return ficha, "confirmar", "relleno", False
    if not an:
        return ficha, None, None, False
    if an["max"] < hoy:
        if ficha and ficha < hoy:
            return ficha, None, None, True
        return (ficha, "confirmar" if ficha else "cerrada", "cierra", False) if an["varios"] else (ficha, "cerrada", "cierra", True)
    if not ficha:
        una = an["exacta"] and not an["varios"]
        return (an["max"] if una else None), None, None, una
    if ficha < hoy:
        return (None, "confirmar", "amplia", False) if an["min"] >= hoy and (an["amplia"] or not an["varios"]) else (ficha, None, None, True)
    if ficha in an["fechas"] and not an["amplia"]:
        return ficha, None, None, True
    if ficha > an["max"] + (dt.timedelta(0) if an["exacta"] else HOLGURA_FICHA):
        if an["exacta"] and not an["varios"]:
            return an["max"], None, "antes", True
        return ficha, "confirmar", "antes", False
    if ficha < an["min"] - HOLGURA:
        return (ficha, None, None, False) if an["varios"] else (ficha, None, "despues", True)
    return ficha, None, None, True
