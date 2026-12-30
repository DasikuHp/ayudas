"""python pruebas/prueba.py — casos de la lógica que, si falla, engaña a alguien: plazos, a dedo, lugares."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import prepara as p

HOY = dt.date(2026, 12, 30)
BASE = dict(id="1", nombre="Ayudas al alquiler para jóvenes 2027", nivel="LOCAL", organo="X", unidad="X", tipo="Concurrencia competitiva - canónica",
            total=1000, para=[p.PERSONA], sectores=[], regiones=["ES617 - Málaga"], fin="", instrumentos=[], bases=None, sede=None,
            registro="2026-12-20", desde=None, hasta=None, abierto=False, txtDesde=None, txtHasta=None, boletin=None, docs=0)
arbol, _ = p.lee_arbol()


def una(**k):
    r = p.prepara([{**BASE, **k}], HOY, arbol)[0]
    return r[0] if r else None


def caso(que, ok):
    print("ok  " if ok else "MAL ", que)
    return ok


C = [
    caso("vence hoy: sigue abierta", una(hasta="2026-12-30")["e"] == "abierta"),
    caso("venció ayer: fuera", una(hasta="2026-12-29", abierto=True) is None),
    caso("abre mañana: pronto", una(desde="2026-12-31", hasta="2027-01-31")["e"] == "pronto"),
    caso("fechas al revés: fuera", una(desde="2027-02-01", hasta="2027-01-01") is None),
    caso("plazo en días: no se calcula fecha", una(txtHasta="20 días hábiles desde la publicación").get("h") is None),
    caso("plazo en días: se enseña el texto", una(txtHasta="20 días hábiles desde la publicación")["th"].startswith("20 días")),
    caso("plazo en días de hace tres meses: fuera", una(txtHasta="20 días hábiles", registro="2026-10-01") is None),
    caso("fecha escrita futura", una(txtHasta="hasta el 31 de octubre de 2027")["h"] == "2027-10-31"),
    caso("fecha escrita pasada: fuera", una(txtHasta="04/12/2026") is None),
    caso("dos fechas en el texto: no elige", una(txtHasta="31/01/2027 o 28/02/2027").get("h") is None),
    caso("días desde una fecha: no es el fin", una(txtHasta="10 días a partir del 04/12/2026").get("h") is None),
    caso("sin plazo de solicitud: fuera", una(txtHasta="sin plazo de solicitud") is None),
    caso("a dedo (instrumental): fuera", una(tipo="Concesión directa - instrumental", hasta="2027-05-01") is None),
    caso("a dedo (nominativa): fuera", una(tipo="Concesión directa - canónica", nombre="Subvención nominativa al club", hasta="2027-05-01") is None),
    caso("solo entidades: fuera", una(para=["PERSONAS JURÍDICAS QUE NO DESARROLLAN ACTIVIDAD ECONÓMICA"], hasta="2027-05-01") is None),
    caso("región ES = toda España", una(regiones=["ES - ESPAÑA"], hasta="2027-05-01")["l"] == []),
    caso("región desconocida: no es toda España", una(regiones=["XXXX - EXTRA-REGIO"], hasta="2027-05-01")["l"] is None),
    caso("comunidad = todas sus provincias", len(una(regiones=["ES61 - ANDALUCÍA"], hasta="2027-05-01")["l"]) == 8),
    caso("enlace javascript: se descarta", "b" not in una(bases="javascript:alert(1)", hasta="2027-05-01")),
    caso("mayúsculas: recupera el municipio y el romano", p.titulo("XV CONCURSO DE CARTELES DE CÁDIZ PARA EL CARNAVAL", "CÁDIZ") == "XV concurso de carteles de Cádiz para el carnaval"),
    caso("extracto largo: se queda la ayuda", p.titulo("Extracto del acuerdo de la Junta de Gobierno Local del Ayuntamiento de Ascó de fecha 11 de noviembre de 2026, por el que se convocan ayudas para el comedor escolar") == "Ayudas para el comedor escolar"),
    caso("comercio local no es un apuro social", p.tema({"nombre": "Campaña social de comercio local 2027", "fin": ""}) == "negocio"),
    caso("emergencia social", p.tema({"nombre": "Ayudas de emergencia social 2027", "fin": ""}) == "social"),
    caso("título corto: se queda el oficial", una(nombre="Ayudas 2027", hasta="2027-05-01")["t"] == "Ayudas 2027"),
]
print(sum(C), "de", len(C))
sys.exit(0 if all(C) else 1)
