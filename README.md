# Ayudas a mano

Las subvenciones, becas y premios públicos de España que una persona, un autónomo o una pyme **puede pedir hoy**, por
provincia y tema, ordenados por los días que quedan. Sin registro.

| Archivo | Qué hace |
|---|---|
| `recoge.py` | Baja de la BDNS (fuente oficial) las convocatorias de los últimos 90 días. Incremental. |
| `prepara.py` | Quita las concedidas a dedo y las cerradas, asigna tema, limpia el título → `sitio/ayudas.json`. |
| `sitio/` | La página. Estática: sirve en cualquier alojamiento. |
| `pruebas/prueba.py` | Casos de plazos, concesiones a dedo, lugares, temas y títulos. |
| `.github/workflows/diario.yml` | Cada día, y con cada cambio: pruebas, descarga y datos nuevos. Publica solo si GitHub Pages está activado. |

```bash
python recoge.py && python prepara.py && python -m http.server -d sitio
```

Solo hace falta Python 3; no hay dependencias.

## Reglas

- Ninguna fecha ni importe se deduce. Si la fuente dice «20 días hábiles», se enseña eso.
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
3. Actions → «Actualizar ayudas» → Run workflow.

## Pendiente antes de abrirla al público

- Aviso legal con los datos del titular si se cobra o se pone publicidad (LSSI).
- Comprobar que la BDNS responde a los servidores de GitHub.
