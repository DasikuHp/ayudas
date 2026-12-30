"""datos/bruto.jsonl -> datos/ayudas.json: solo lo que alguien puede pedir hoy o pronto, en temas de la vida normal.

Regla de la casa: no se enseña ninguna fecha ni importe deducidos. Si la fuente solo da el plazo en texto, se enseña ese
texto. Y una ayuda solo sale como abierta si el anuncio oficial, cuando lo hay, no dice lo contrario (plazos.py).
"""
import datetime as dt, json, os, re, sys

from plazos import anunciado, caducado, contrasta, fecha, llano

AQUI = os.path.dirname(os.path.abspath(__file__))
PERSONA = "PERSONAS FÍSICAS QUE NO DESARROLLAN ACTIVIDAD ECONÓMICA"
NEGOCIO = "PYME Y PERSONAS FÍSICAS QUE DESARROLLAN ACTIVIDAD ECONÓMICA"
MINIMO = 500  # por debajo no se genera nada: mejor los datos de ayer que una página vacía
RECIENTE = 45  # días desde el registro en que un plazo sin fecha todavía puede estar vivo


# El primero que casa manda; el orden va de lo concreto a lo general.
TEMAS = [
    ("empleo", r"contratacion (de |del )?(personal|predoctoral|laboral|investigador)|contratos? predoctoral|personal investigador"),
    ("cultura", r"\bconcurso\b(?! de meritos)|\bconcurs\b|certamen"),
    ("negocio", r"comercio (local|minorista|de proximidad)|\bcomerc(io|ios|os|iantes)\b|escaparat|hosteler"),
    ("vivienda", r"alquiler|arrendamiento|vivienda|lloguer|habitatge|aluguer|alugueiro|hipotec|rehabilitacion|\bibi\b|fachada|ascensor|alokairu|etxebizitza"),
    ("familia", r"nacimiento|natalidad|adopcion|familias? numeros|guarderia|escuela infantil|escoles? bressol|0 ?[-a] ?3|conciliacion|naixement|natalitat|nacemento|hij[oa]s|monoparental|bebe|campament"),
    ("estudios", r"\bbecas?\b|\bbeques?\b|\bbolsas? de estud|estudi|universi|libros|llibres|material escolar|matricula|erasmus|comedor|menjador|transporte escolar|formacion|alumn|\bfp\b|escolar"),
    ("salud", r"discapaci|dependencia|dependent|autonomia personal|discapacitat|protesis|dental|dentist|gafas|celiac|mayores|gent gran|tercera edad|cuidador|enferm"),
    ("social", r"emergencia|social|ingreso minimo|renta|vulnerab|exclusion|violencia|alimentos|suministros|pobreza|necesidad|migra|cooperacion|pensionist"),
    ("coche-energia", r"vehiculo|coche|moves|taxi|fotovolta|autoconsumo|energetic|renovable|caldera|electrodomest|bicicleta|biomasa|\btransporte\b"),
    ("empleo", r"desemple|contratacion|empleo|insercion laboral|\bocupacio|emprego|parados|practicas|trabajador"),
    ("campo", r"agricol|agrari|ganader|pesca|pesquer|forestal|explotacion|rural|leader|\bpac\b|viñedo|vinedo|cultivo|apicol|ramader"),
    ("negocio", r"autonom|emprend|pyme|empresa|comercio|comerc|negoci|digitaliza|industria|turis|hostel|artesan|autoempleo|inversion|innovacion|export"),
    ("cultura", r"premi|concurso|certamen|concurs|cultur|artist|music|teatr|deport|esport|libro|literari|fotograf|pintura|fiestas|carnaval|belen|cabalgata|disfra|cine|audiovisual|festival"),
]
FINALIDAD = {"acceso a la vivienda": "vivienda", "agricultura": "campo", "comercio": "negocio", "cultura": "cultura", "desempleo": "empleo",
             "educacion": "estudios", "fomento del empleo": "empleo", "industria": "negocio", "investigacion": "estudios",
             "sanidad": "salud", "servicios sociales": "social", "otras prestaciones": "social", "transporte": "coche-energia"}
# Dadas a dedo a un beneficiario con nombre: están en el registro, pero no se pueden solicitar.
A_DEDO = re.compile(r"nominativ|nominad[ao]|concesion directa,? a |convenio (de colaboracion )?(entre|con)\b|subvencio(n)? directa a|a favor de")


COMUNES = set("ayuntamiento ajuntament universidad universitat comunidad provincia diputacion diputacio consejo cabildo consell comarca comarcal provincial insular "
              "foral instituto valle villa puerto real nueva mayor alto baja bajo alta general autonoma politecnica estudi santa santo".split())


def tema(x):
    n = llano(x["nombre"])
    for t, p in TEMAS:
        if re.search(p, n):
            return t
    f = llano(x.get("fin"))
    return next((t for k, t in FINALIDAD.items() if k in f), "otras")


def titulo(s, organo=""):
    """Quita la burocracia del principio y las MAYÚSCULAS. No resume ni reescribe: el nombre oficial se enseña aparte."""
    s = re.sub(r"\s+", " ", s or "").strip(" .\"'«»_-")
    letras = [c for c in s if c.isalpha()]
    propios = []
    if letras and sum(c.isupper() for c in letras) / len(letras) > 0.6:
        s = s.lower()
        propios = [w for w in re.findall(r"\w{4,}", organo or "") if llano(w) not in COMUNES]
    antes = None
    while antes != s:
        antes = s
        s = re.sub(r"^(extracto|extracte|resoluci[oó]n?|resolució|orden|orde|ordre|decreto|acuerdo|acord|anuncio|anunci|edicto|edicte)\b[^;]{0,220}?"
                   r"(por (la|el|los|las) (que|cual|cuales) se (convocan?|aprueban?|establecen?|regulan?|publican?)|pola? que se \w+|pel(s)? qual(s)? s['’`´]?\w+|de la convocatoria (de|para)|de convocatoria (de|para)|se convocan?|:)\s*", "", s, flags=re.I)
        s = re.sub(r"^(bases? (reguladoras?|generales?|espec[ií]ficas?)[^,:]{0,12}?(de la|de las|de|para la|para|y)\s+)", "", s, flags=re.I)
        s = re.sub(r"^(la\s+|las\s+)?(convocatoria|convocat[oò]ria)( p[uú]blica| anticipada)?( y bases)?( \d{4})?( de concesi[oó]n)?( (de|para|para la concesi[oó]n de|de la|de las|per a|per))?\s+(?=\w)", "", s, flags=re.I)
        s = re.sub(r"^(las?|el|los|les|els) (bases?|convocatorias?|concesi[oó]n|procedimiento)\b", r"\2", s, flags=re.I)
        s = re.sub(r"^(procedimiento (de|para la) )?concesi[oó]n de (las |los |la )?(?=\w)", "", s, flags=re.I)
        s = re.sub(r"^bases? reguladoras?,? (y (se )?convoca\w*,? )?(para la concesi[oó]n de |de la concesi[oó]n de |que rigen |de |del |para )?(las |los |la |el )?(?=\w)", "", s, flags=re.I)
        s = re.sub(r"^(en r[eé]gimen de concurrencia( competitiva)?,?\s*(de|para)?\s*)", "", s, flags=re.I)
    s = re.sub(r"^(del|de la|de las|de los|de)\s+", "", s.strip(" .,:;-\"'"), flags=re.I)
    s = re.sub(r"\b[ivxl]{2,6}\b(?=\s)", lambda m: m[0].upper() if re.fullmatch(r"x{0,3}(ix|iv|v?i{0,3})|xl", m[0]) else m[0], s)
    for w in propios:  # al pasar de MAYÚSCULAS a minúsculas se pierden los nombres propios: se recuperan los del organismo
        s = re.sub(r"\b%s\b" % re.escape(w.lower()), w.capitalize(), s)
    return (s[:1].upper() + s[1:]) if len(s) > 12 else None


def lugares(regiones, arbol):
    """Códigos NUTS de provincia que cubre. [] = toda España; None = la fuente no lo dice."""
    out = set()
    for r in regiones:
        c = r.split(" - ")[0].strip()
        if c == "ES":
            return []
        out |= arbol.get(c, set())
    out = sorted(c for c in out if re.match(r"ES\d{3}$", c))
    return out or None


def lee_arbol():
    with open(os.path.join(AQUI, "datos", "regiones.json"), encoding="utf-8") as f:
        raices = json.load(f)
    arbol, nombres = {}, {}

    def baja(n):
        c, _, nom = n["descripcion"].partition(" - ")
        c = c.strip()
        nombres[c] = nom.strip()
        hijos = set().union(*(baja(h) for h in n["children"])) if n["children"] else {c}
        arbol[c] = hijos
        return hijos

    for r in raices:
        baja(r)
    return arbol, nombres


MESES = {m: i + 1 for i, m in enumerate("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())}


def fecha_escrita(s):
    """Fecha completa escrita en el texto del plazo, solo si hay exactamente una y el texto no cuenta días desde otra cosa."""
    s = llano(s)
    if re.search(r"\bdias?\b(?! \d)|\bmes(es)?\b|a partir|siguiente|semana", s):
        return None
    f = [(int(a), int(m), int(d)) for d, m, a in re.findall(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](20\d\d)\b", s)]
    f += [(int(a), MESES[m], int(d)) for d, m, a in re.findall(r"\b(\d{1,2}) de (%s) (?:de |del )?(20\d\d)\b" % "|".join(MESES), s)]
    if len(set(f)) != 1:
        return None
    try:
        return dt.date(*f[0]).isoformat()
    except ValueError:
        return None


def estado(x, hoy, vigente=False):
    """abierta | pronto | confirmar | None (no se enseña)"""
    d, h = fecha(x["desde"]), fecha(x["hasta"])
    if d and h and h < d:
        return None
    if h:
        return None if h < hoy else "pronto" if d and d > hoy else "abierta"
    if d and d > hoy:
        return "pronto"
    if not vigente and caducado(x.get("txtHasta"), max(filter(None, (d, fecha(x["registro"]))), default=None), hoy):
        return None
    if x.get("abierto"):
        return "abierta"
    txt, reg = llano(x.get("txtHasta")), fecha(x["registro"])
    if vigente or txt and "sin plazo" not in txt and reg and (hoy - reg).days <= RECIENTE:
        return "confirmar"
    return None


def web(u):
    u = (u or "").strip()
    if re.match(r"^www\.", u):
        u = "https://" + u
    return u if re.match(r"^https?://[^\s\"'<>]+\.[^\s\"'<>]+$", u) else None


def prepara(filas, hoy, arbol):
    out, por = [], {}
    def fuera(m):
        por[m] = por.get(m, 0) + 1
    for x in filas:
        x = {**x, "hasta": x["hasta"] or fecha_escrita(x["txtHasta"]), "desde": x["desde"] or fecha_escrita(x["txtDesde"])}
        if "instrumental" in x["tipo"].lower():
            fuera("a dedo"); continue
        if A_DEDO.search(llano(x["nombre"])) and "concurrencia" not in x["tipo"].lower():
            fuera("a dedo"); continue
        if not ({PERSONA, NEGOCIO} & set(x["para"])):
            fuera("no es para personas ni negocios"); continue
        an = anunciado(x.get("anuncios"), hoy)
        hasta, forzado, aviso, contrastada = contrasta(fecha(x["hasta"]), an, hoy, bool(fecha_escrita(x["txtHasta"])))
        if forzado == "cerrada":
            fuera("el anuncio oficial dice que ya cerró" if fecha(x["hasta"]) else "plazo cerrado o sin plazo"); continue
        ficha_dice, x["hasta"] = x["hasta"], hasta.isoformat() if hasta else None
        e = forzado or estado(x, hoy, bool(an))
        if not e:
            fuera("plazo cerrado o sin plazo"); continue
        t = titulo(x["nombre"], x["organo"]) or re.sub(r"\s+", " ", x["nombre"]).strip()
        o = {"id": x["id"], "t": t, "e": e, "k": tema(x), "o": x["organo"], "n": x["nivel"],
             "l": lugares(x["regiones"], arbol), "p": (1 if PERSONA in x["para"] else 0) + (2 if NEGOCIO in x["para"] else 0)}
        limpio = re.sub(r"\s+", " ", x["nombre"]).strip()
        for k, v in (("of", limpio if limpio != t else None), ("r", x["registro"]), ("d", x["desde"]), ("h", x["hasta"]), ("m", x["total"] or None),
                     ("td", x["txtDesde"] if not x["desde"] else None), ("th", x["txtHasta"] if not x["hasta"] else None),
                     ("v", int(contrastada)), ("w", [aviso, ficha_dice, an and an["dice"], an and an["pub"]] if aviso else None),
                     ("ad", (["varios"] if an["varios"] else [an["dice"], an["pub"]]) if an and not aviso and not x["hasta"] else None),
                     ("b", web(x["bases"])), ("s", web(x["sede"]))):
            if v:
                o[k] = re.sub(r"\s+", " ", v).strip() if isinstance(v, str) else v
        if e == "confirmar":
            o.pop("h", None)  # sin fecha fiable no hay cuenta atrás; la que da la ficha va en el aviso
        out.append(o)
    orden = {"abierta": 0, "pronto": 1, "confirmar": 2}
    out.sort(key=lambda o:
             (orden[o["e"]], (o.get("h") if o["e"] == "abierta" else o.get("d")) or "9999", o["id"]))
    return out, por


def main(hoy=None):
    hoy = hoy or dt.date.today()
    arbol, nombres = lee_arbol()
    with open(os.path.join(AQUI, "datos", "bruto.jsonl"), encoding="utf-8") as f:
        filas = list({(x := json.loads(l))["id"]: x for l in f if l.strip()}.values())
    ayudas, fuera = prepara(filas, hoy, arbol)
    if len(ayudas) < MINIMO:
        raise SystemExit(f"solo {len(ayudas)} ayudas (mínimo {MINIMO}): la fuente ha cambiado o la descarga está a medias; no se publica")
    d = {"hoy": hoy.isoformat(), "miradas": len(filas), "fuera": fuera, "ayudas": ayudas}
    # Comunidad -> [[código, provincia o isla]...], para el desplegable.
    d["zonas"] = [[nombres[c].title().replace(" De ", " de ").replace(" La ", " la ").replace(" Y ", " y ").replace(" Del ", " del "),
                   sorted(([h, nombres[h]] for h in arbol[c]), key=lambda z: llano(z[1]))]
                  for c in sorted((c for c in nombres if re.match(r"ES\d\d$", c)), key=lambda c: llano(nombres[c]))]
    with open(os.path.join(AQUI, "sitio", "ayudas.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    return d


if __name__ == "__main__":
    import collections
    d = main(dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None)
    print("miradas", d["miradas"], "| se pueden pedir", len(d["ayudas"]), "| fuera", d["fuera"])
    print(collections.Counter(a["e"] for a in d["ayudas"]), collections.Counter(a["k"] for a in d["ayudas"]).most_common())
