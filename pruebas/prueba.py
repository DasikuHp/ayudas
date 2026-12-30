"""python pruebas/prueba.py — casos de la lógica que, si falla, engaña a alguien: plazos, a dedo, lugares."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import prepara as p

HOY = dt.date(2026, 12, 30)
BASE = dict(id="1", nombre="Ayudas al alquiler para jóvenes 2027", nivel="LOCAL", organo="X", unidad="X", tipo="Concurrencia competitiva - canónica",
            total=1000, para=[p.PERSONA], sectores=[], regiones=["ES617 - Málaga"], fin="", instrumentos=[], bases=None, sede=None,
            registro="2026-12-20", desde=None, hasta=None, abierto=False, txtDesde=None, txtHasta=None, anuncios=[], docs=0)
arbol, _ = p.lee_arbol()


def una(**k):
    r = p.prepara([{**BASE, **k}], HOY, arbol)[0]
    return r[0] if r else None


def anun(txt, pub="2026-11-18", **k):
    return una(anuncios=[{"pub": pub, "url": None, "txt": txt}], **k)


def caso(que, ok):
    print("ok  " if ok else "MAL ", que)
    return bool(ok)


# Redacciones reales de la BDNS (número de convocatoria en cada caso).
TORRENT = "Quinto. Plazo y forma de presentación de la solicitud y justificación. El plazo para la presentación de solicitudes será de 15 días hábiles desde el día siguiente de la publicación del extracto de esta convocatoria en el Boletín Oficial de la Provincia."
MES = "Plazo de presentación de solicitudes Un mes a contar desde el día siguiente al de la publicación del presente extracto en el Diari Oficial de la Generalitat Valenciana."
PAIPORTA = "Plazo de presentación de solicitudes: Para la línea 1 el plazo de presentación de solicitudes será de 30 días naturales contados desde el día siguiente a la publicación de este extracto en el BOP de la provincia de Valencia. Para la línea 2 de emprendedores el plazo de solicitud será desde el día siguiente a la publicación de este extracto en el BOP de la provincia de Valencia hasta el 10 de diciembre."
FIJO = "Quinto. Plazo de presentación de solicitudes. Será desde el 2 de diciembre de 2026 hasta el 20 de enero de 2027, ambos incluidos."
VACIOS = "Plazo y forma de presentación de solicitudes. 1. El plazo para la presentación de la solicitud será de tres meses contados a partir del décimo día hábil siguiente al de la publicación de la resolución en el Diari Oficial."
JUSTIF = "El plazo máximo para la presentación de la justificación será de un mes contado desde la publicación de la concesión en el BOP."
ERASMUS = "Plazo de presentación de solicitudes. El plazo para la presentación de solicitudes termina el 1 de octubre de 2026 a las 12.00 horas para los proyectos que comiencen entre el 1 de enero y el 31 de mayo de 2027."
DOS = ("Plazo de solicitud. Las personas beneficiarias presentarán las solicitudes en los siguientes plazos: a) Para el alumnado participante en acciones formativas finalizadas con anterioridad a la fecha de publicación de esta resolución, "
       "el plazo de presentación de solicitudes será de 1 mes a partir del día siguiente de la publicación de la presente resolución en el DOGV. b) Para el alumnado de acciones que finalicen después, el plazo será de 1 mes desde el día de finalización.")
AMPLIA = [{"pub": "2026-12-20", "url": None, "txt": "Ampliación de plazo. Ampliar el plazo de presentación de solicitudes de ayudas hasta el 15 de enero de 2027."},
          {"pub": "2026-11-02", "url": None, "txt": "Plazo de presentación de solicitudes: 15 días hábiles desde el día siguiente a la publicación de este extracto en el BOE."}]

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
    # La ficha contra el anuncio.
    caso("ficha abierta hasta 2027, anuncio de 15 días ya pasados: fuera (940941)", anun(TORRENT, hasta="2027-10-21") is None),
    caso("ficha hasta fin de año, anuncio de un mes ya pasado: fuera (894502)", anun(MES, "2026-03-30", hasta="2026-12-31") is None),
    caso("dos líneas, la última ya cerrada: no sale como abierta (923051)", (anun(PAIPORTA, "2026-08-11", hasta="2026-12-31") or {"e": "x", "w": ["cierra"]})["w"][0] == "cierra"),
    caso("dos líneas: la segunda sigue viva, no se quita", anun(PAIPORTA.replace("10 de diciembre", "10 de febrero"), "2026-08-11", hasta="2027-02-10")["e"] == "abierta"),
    caso("anuncio reciente en días y ficha a un año vista: por confirmar, sin cuenta atrás", (lambda o: o["e"] == "confirmar" and "h" not in o and o["w"][0] == "antes")(anun(TORRENT, "2026-12-22", hasta="2027-10-21"))),
    caso("ficha y anuncio cuadran: abierta y contrastada", (lambda o: o["e"] == "abierta" and o["v"] == 1 and "w" not in o)(anun(FIJO, "2026-12-01", hasta="2027-01-20"))),
    caso("sin anuncio: abierta, pero no contrastada", (lambda o: o["e"] == "abierta" and "v" not in o)(una(hasta="2027-01-20"))),
    caso("fechas distintas: manda la primera, con aviso", (lambda o: o["h"] == "2027-01-20" and o["w"][0] == "antes")(anun(FIJO, "2026-12-01", hasta="2027-03-01"))),
    caso("la ficha va por delante del anuncio: se queda la ficha, con aviso", (lambda o: o["h"] == "2027-01-05" and o["w"][0] == "despues")(anun(FIJO, "2026-12-01", hasta="2027-01-05"))),
    caso("ficha sin fecha y anuncio con fecha escrita: se usa la escrita", anun(FIJO, "2026-12-01")["h"] == "2027-01-20"),
    caso("ficha sin fecha y anuncio en días: no se calcula, se enseña con su publicación", (lambda o: "h" not in o and o["ad"] == ["15 días hábiles", "2026-12-22"])(anun(TORRENT, "2026-12-22"))),
    caso("ficha sin fecha y anuncio en días ya pasados: fuera", anun(TORRENT, txtHasta="15 días hábiles") is None),
    caso("plazo que empieza días después de publicarse: no se da por cerrado antes de tiempo (943787)", anun(VACIOS, "2026-11-25", hasta="2027-02-16")["e"] == "abierta"),
    caso("plazo de justificar no es el de pedir (932286)", anun(JUSTIF, "2026-03-01", hasta="2027-02-16")["e"] == "abierta"),
    caso("la fecha de los proyectos no es la de cierre (928663)", anun(ERASMUS, "2026-09-11", hasta="2026-10-01") is None),
    caso("marcada como abierta, pero daba 10 días en abril: fuera (899607)", una(abierto=True, registro="2026-04-20", txtHasta="10 días hábiles desde publicación en BOP") is None),
    caso("tres meses desde un hecho propio: sigue (952183)", una(abierto=True, registro="2026-04-20", txtHasta="3 meses desde el sacrificio de los animales")["e"] == "abierta"),
    caso("concesión directa con coma: es a dedo (900745)", una(tipo="Concesión directa - canónica", nombre="Subvención, en régimen de concesión directa, a Fundación ASTI", hasta="2027-05-01") is None),
    caso("31 de diciembre sin anuncio: puede ser relleno, por confirmar", (lambda o: o["e"] == "confirmar" and "h" not in o and o["w"][0] == "relleno")(una(desde="2026-01-01", hasta="2026-12-31"))),
    caso("31 de diciembre escrito también con palabras: abierta", una(hasta="2026-12-31", txtHasta="Hasta el 31 de diciembre de 2026")["e"] == "abierta"),
    caso("31 de diciembre que el anuncio confirma: abierta", anun(FIJO.replace("20 de enero de 2027", "31 de diciembre de 2026"), "2026-12-01", hasta="2026-12-31")["e"] == "abierta"),
    caso("dos supuestos a) y b): no se quita, por confirmar (896656)", anun(DOS, "2026-04-09", hasta="2026-12-31")["e"] == "confirmar"),
    caso("varios plazos sin fecha en la ficha: no se enseña uno como si fuera el único (906667)", anun(DOS, "2026-12-20")["ad"] == ["varios"]),
    caso("errata de año en el anuncio: no se quita (949825)", anun("Plazo de presentación de solicitudes. Finalizará el 30 de enero de 2026.", "2026-12-29", hasta="2027-01-27")["h"] == "2027-01-27"),
    caso("treinta y un días no es un día (947802)", anun("Plazo de presentación de solicitudes: Treinta y un (31) días hábiles, contados a partir del día siguiente al de la publicación de este extracto en el Boletín Oficial.", "2026-12-15")["ad"][0] == "31 días hábiles"),
    caso("tres meses desde el nacimiento: no se quita (889807)", anun("Plazo de presentación de solicitudes. Será de 3 meses desde la fecha de nacimiento o adopción, o desde la publicación del presente extracto en el B.O.C. y L.", "2026-03-02", hasta="2027-03-31")["e"] == "abierta"),
    caso("diez días desde que se publica cada oferta: no se quita (925616)", anun("Plazo de presentación de solicitudes. Un plazo no inferior a diez días desde el día siguiente de la publicación de la oferta de cada una de las plazas BIPs.", "2026-08-21", hasta="2027-03-31")["e"] == "abierta"),
    caso("dos tramos, el segundo vivo: no se quita (922441)", anun("Plazo de presentación de solicitudes. Se organizará en dos tramos, el primero para las presentadas desde el día siguiente a la publicación hasta el 10 de octubre de 2026, y el segundo, para las presentadas entre el 11 de octubre de 2026 y el 15 de enero de 2027, según el modelo oficial.", "2026-07-31", hasta="2027-01-15")["h"] == "2027-01-15"),
    caso("abierta todo el curso fuera del plazo ordinario: no se quita (909377)", anun("Plazo de presentación de solicitudes El plazo ordinario de presentación de solicitudes será del 12 de mayo al 12 de junio de 2026, ambos incluidos. La convocatoria permanecerá abierta durante todo el curso escolar para la presentación de solicitudes fuera del plazo ordinario.", "2026-06-04", abierto=True)["e"] == "abierta"),
    caso("el final de las estancias no es el del plazo (915710)", "w" not in anun("Plazo de presentación de solicitudes: el que fije la convocatoria para realizar las movilidades entre el 1 de junio de 2026 y el 31 de julio de 2028.", "2026-07-02", hasta="2028-03-31")),
    caso("cada mes tiene su plazo: no se quita (939465)", anun("Plazo de presentación de solicitudes. Las solicitudes de costes salariales deberán presentarse dentro del mes siguiente al de referencia. Se exceptúan las solicitudes de octubre de 2026, que deberán presentarse hasta el 30 de noviembre de 2026.", "2026-11-05", hasta="2027-01-31")["e"] == "confirmar"),
    caso("plazo según cuándo se pidió la licencia: no se quita (914829)", anun("Plazo de presentación de solicitudes: si la solicitud de licencia se ha presentado entre los días 1 de enero y 30 de junio de 2026, hasta el 31 de julio de 2026. Si la solicitud de licencia se ha presentado entre los días 1 de julio y 31 de diciembre de 2026, en el plazo de un mes.", "2026-06-29", hasta="2027-01-31")["e"] == "confirmar"),
    caso("«publicado con posterioridad al 1 de enero» no es un cierre (940850)", anun("El plazo de presentación de solicitudes será publicado en el boletín oficial de la provincia con posterioridad al 1 de enero de 2027.", hasta="2027-10-31")["h"] == "2027-10-31"),
    caso("la fecha de justificar no reabre una cerrada (904076)", anun("Plazo. La presentación de los documentos justificativos para el pago de la subvención finalizará el 31 de agosto de 2027.", "2026-05-13", hasta="2026-08-17") is None),
    caso("anuncio con fecha futura por errata: no reabre una cerrada (936399)", anun("Plazo de presentación de las solicitudes: 15 días naturales contados a partir del día siguiente a la publicación de la presente convocatoria en el BOP.", "2027-10-23", hasta="2026-11-07") is None),
    caso("la ficha descuenta la Navidad: cuadra, sin aviso (947141)", (lambda o: o["h"] == "2027-01-13" and "w" not in o)(anun("Plazo de presentación de solicitudes. Será de diez días hábiles, comenzando su cómputo a partir del día siguiente al de la publicación en el Boletín Oficial.", "2026-12-16", hasta="2027-01-13"))),
    caso("plazo extraordinario que la ficha también dice: por confirmar (937335)", (anun("Plazo de presentación de solicitudes. Hasta el 30 de noviembre de 2026. No obstante, con carácter extraordinario, podrán admitirse y tramitarse aquellas solicitudes de ayudas presentadas con posterioridad a esa fecha y hasta el 31 de diciembre de 2026, siempre que se acredite documentalmente.", "2026-11-02", txtHasta="30 noviembre de 2026. No obstante, con carácter extraordinario, hasta el 31 de diciembre de 2026.") or {"e": None})["e"] == "confirmar"),
    caso("ampliación de plazo: manda la última fecha", una(anuncios=AMPLIA, hasta="2027-01-15")["h"] == "2027-01-15"),
    caso("ficha cerrada pero plazo ampliado en el anuncio: por confirmar (931561)", una(anuncios=AMPLIA, hasta="2026-12-04")["w"][0] == "amplia"),
]
print(sum(C), "de", len(C))
sys.exit(0 if all(C) else 1)
