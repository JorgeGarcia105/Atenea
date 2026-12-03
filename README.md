# ATENEA M08 — Demo Day

Prototipo local de orientación académica con ejemplos ficticios y tres fichas oficiales acotadas de la Universidad de Caldas: certificados SIA, tarifas 2026 y traslados o transferencias 2027-1. No se conecta a servicios institucionales ni envía correos.

## Ejecutar

Desde esta carpeta, con Python 3.10 o superior:

```powershell
python -m pip install -r requirements.txt
python .\ATENEA_DemoDay_M08.py --test
python .\atenea_demo_web.py
```

Abre `http://127.0.0.1:8765`. El banco de evaluación integrado corre 17 casos con planificador de reglas y obtuvo 16/17 en la última validación. A03-S conserva una abstención por baja coincidencia léxica; los resultados no son una prueba estadística general. Los botones de **Base documental** descargan el paquete de prueba y generan los resultados CSV, JSON, PNG y ZIP.

Para abrir la variante visual universitaria con el mismo backend, visita `http://127.0.0.1:8765/atena_demo_universidad.html`.

## Planificadores y controles

El modo predeterminado usa reglas deterministas. Para habilitar Qwen local, instala `torch` y `transformers`, descarga sus pesos y ejecuta `python .\atenea_demo_web.py --use-model`; entonces estarán disponibles el selector y la comparación lado a lado. Qwen puede tardar y sus resultados pueden variar.

La calculadora valida expresiones con AST; las acciones sensibles requieren aprobación y se deniegan por defecto. El calendario calcula una fecha estimada de 15 días hábiles, sin descontar festivos. La interfaz principal guarda hasta 30 ejecuciones en `localStorage` del navegador; no ingreses datos personales.

## Archivos

- Agente, grafo y pruebas: `ATENEA_DemoDay_M08.py`
- Servidor e interfaz: `atenea_demo_web.py`, `atenea_demo.html`
- Corpus y documentos cargados: `knowledge/`
- Cuaderno autocontenido: `ATENEA_DemoDay_M08_Colab.ipynb`
- Grafo exportado: `ATENEA_M08_grafo.mmd`
- Exportador y paquete de pruebas: `atenea_exports.py`, `datos_prueba/`
- Pruebas de seguridad y descarga: `ATENEA_M08_pruebas_instruccion.py`, `ATENEA_M08_pruebas_exportacion.py`
- Participante: Jorge Iván García Torres
- Guion y ficha: `Guion_Demo_Day_ATENEA.pdf`, `Ficha_Tecnica_ATENEA_M08.pdf`

## Base documental

El corpus de demostración está separado en archivos Markdown dentro de `knowledge/`.
La mayoría de sus documentos son ficticios. Las fichas oficiales D13, D14 y
D15 se revisaron el 3 de diciembre de 2026: D13 resume el [aviso de certificados
académicos en el SIA](https://intranet.ucaldas.edu.co/certificados-academicos-ahora-disponibles-en-el-sia/)
para estudiantes ingresados desde 2021; D14 resume la [guía de tarifas de
certificados para 2026](https://viceacademica.ucaldas.edu.co/wp-content/uploads/2026/01/GUIA-CERTIFICADOS.pdf);
D15 resume la [página de traslados y transferencias para la convocatoria
2027-1](https://viceacademica.ucaldas.edu.co/traslados-y-transferencias/).
D14 no respalda tarifas de años posteriores y D15 no publica fechas de
convocatorias futuras. El aviso D13 no fija tiempos de expedición.
La interfaz principal permite cargar `.txt` y `.md` UTF-8 de hasta 128 KiB.
Los archivos se guardan en `knowledge/uploads/`; por defecto quedan como
**No verificado** y no se indexan. Para incluirlos, quien los carga debe marcar
que revisó la vigencia e indicar la URL oficial. ATENEA registra esa confirmación,
pero no descarga ni verifica automáticamente la URL. La carpeta del proyecto
está en OneDrive; no cargues documentos privados o restringidos.

Las respuestas con recuperación muestran identificador, origen, fecha declarada
de revisión y un fragmento del documento. No se admiten PDF ni otros formatos.
Si se pregunta por la Universidad de Caldas, ATENEA solo usa documentos
indexados que la mencionan. Las fichas oficiales añadidas cubren únicamente
certificados y traslados/transferencias; para requisitos de grado y calendarios
sin fuente vigente, se abstiene en vez de reutilizar datos ficticios. Los
archivos de biblioteca de 2019 se excluyeron del corpus activo y se ofrecen
solo como fixture histórico.
# Atenea
