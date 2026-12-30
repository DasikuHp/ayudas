# Ayudas a mano

Las subvenciones, becas y premios públicos de España que una persona, un autónomo o una pyme **puede pedir hoy**, por
provincia y tema, ordenados por los días que quedan. Sin registro.

| Archivo | Qué hace |
|---|---|
| `recoge.py` | Baja de la BDNS (fuente oficial) las convocatorias del último año, con el texto de su anuncio. Incremental: la primera vez tarda en torno a una hora; después, minutos. |
| `plazos.py` | Lee el plazo en el anuncio oficial y lo contrasta con la fecha de la ficha. |
| `prepara.py` | Quita las concedidas a dedo y las cerradas, asigna tema, limpia el título → `sitio/ayudas.json`. |
| `sitio/` | La página. Estática: sirve en cualquier alojamiento. |
| `pruebas/prueba.py` | Casos de plazos, concesiones a dedo, lugares, temas y títulos. |
| `.github/workflows/diario.yml` | Cada día, y con cada cambio: pruebas, descarga y datos nuevos. Publica solo si GitHub Pages está activado. |

```bash
python recoge.py && python prepara.py && python -m http.server -d sitio
```

Solo hace falta Python 3; no hay dependencias.

## Reglas

- No se enseña ninguna fecha ni importe deducidos. Si la fuente dice «20 días hábiles», se enseña eso y cuándo se publicó.
- La fecha de la ficha no basta: a veces da por abierta una ayuda cuyo anuncio ya cerró. Si hay anuncio y se entiende:
  - el anuncio dice que ya cerró → no sale (o sale «por confirmar» con aviso, si tiene varias líneas);
  - las dos fechas no coinciden → se usa la primera y se avisa;
  - no hay anuncio con el que comparar → sale, y se dice que la fecha solo consta en la ficha.
- Un «31 de diciembre» que no se puede contrastar sale «por confirmar»: suele ser un relleno. Medido el 30-12-2026 sobre un año de
  convocatorias, la ficha daba más plazo que el anuncio en 47 de las 129 que ponen esa fecha y se pueden
  comprobar (36 %), y en 144 de las otras 3.670 (4 %).
- Para eso se cuentan los días hábiles con margen, porque no se conocen los festivos locales. Esa cuenta decide si algo sale; nunca se enseña.
- Cada ayuda enlaza a su ficha oficial, que es la que vale.
- Si salen menos de 500 ayudas, no se publica: se quedan los datos del día anterior.

## Licencia de los datos

El [aviso legal de la BDNS](https://www.infosubvenciones.es/bdnstrans/GE/es/avisolegal) (leído el 30-12-2026) permite reutilizarlos,
también con fines comerciales, si se cita la fuente («Origen de los datos: Intervención General de la Administración del
Estado») y la fecha, y no se sugiere que la Administración respalda el sitio. Las **concesiones** con datos personales
tienen límites más estrictos: aquí no se usan, solo convocatorias.

## Publicar

1. Settings → General → Danger Zone: hacer público el repositorio (con uno privado, Pages pide un plan de pago).
2. Settings → Pages → Source: **GitHub Actions**.
3. Actions → «Actualizar ayudas» → Run workflow. Con «Publicar ya» sale en un minuto con los datos guardados aquí.

## Pendiente

- Aviso legal con los datos del titular si se cobra o se pone publicidad (LSSI).
- Las ayudas sin anuncio legible solo tienen la fecha de la ficha. Su plazo está en el PDF de la convocatoria, que aquí no se lee.
