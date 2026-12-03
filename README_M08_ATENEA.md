# ATENEA — solución integrada para el Demo Day (M08)

Este prototipo integra un agente LangGraph con búsqueda documental BM25,
calculadora restringida y creación de borradores con aprobación humana. Retoma
el diseño auditable de M07 como implementación individual autocontenida. La
mayor parte del corpus es ficticia; incluye tres fichas oficiales acotadas de
la Universidad de Caldas sobre certificados SIA, tarifas 2026 y traslados o
transferencias 2027-1. La app no se conecta a servicios institucionales ni
envía correos.

## Preparar el entorno

Desde esta carpeta, con Python 3.10 o superior:

```powershell
python -m pip install -r requirements.txt
```

## Ejecutar

```powershell
python .\ATENEA_DemoDay_M08.py --test
python .\ATENEA_DemoDay_M08.py --demo
python .\ATENEA_DemoDay_M08.py --demo --approve-demo-draft
python .\ATENEA_DemoDay_M08.py --question "Redacta un correo a secretaria@horizonte.example con el asunto: Consulta" --interactive-approval
python .\ATENEA_DemoDay_M08.py --export-graph
python .\ATENEA_DemoDay_M08.py --export-results
python .\ATENEA_M08_pruebas_instruccion.py
python .\ATENEA_M08_pruebas_exportacion.py
```

La demo deniega por defecto la acción sensible. `--approve-demo-draft` simula
una aprobación para el caso de demostración y solo crea un borrador. Para
solicitudes individuales, `--interactive-approval` pausa el grafo y muestra
destinatario y asunto en la terminal para que una persona decida. Sin esa
opción, la aprobación es denegada por defecto. El límite es de tres acciones;
puede cambiarse con `--max-steps` (1–8). `--export-graph` escribe
`ATENEA_M08_grafo.mmd` en la carpeta actual.
`--export-results` crea CSV, JSON, PNG y un ZIP en `ATENEA_M08_salidas/`;
usa `--output-dir` para elegir otra carpeta. La interfaz incluye botones para
descargar el paquete de resultados y el ZIP de documentos de prueba.

El agente elige una acción por turno, ejecuta herramientas con esquema
validado, agrega observaciones y vuelve a planificar hasta terminar. Se detiene
al alcanzar el límite o detectar una acción repetida. Cada ejecución usa un
`thread_id` y un checkpointer en memoria. `start()` deja una aprobación
pendiente y devuelve el hilo; `resume(thread_id, approved)` lo reanuda. El
checkpointer no persiste al cerrar el proceso.

## Interfaz local para la demostración

En una terminal dentro de esta carpeta, inicia el servicio:

```powershell
python .\atenea_demo_web.py
```

Abre `http://127.0.0.1:8765`. La interfaz llama al agente LangGraph real del
archivo Python: prueba una consulta documental, una pregunta sin evidencia,
un cálculo, una estimación de fecha académica y un borrador de correo que
espera aprobación o denegación. Incluye evaluación de 17 casos, umbral BM25
visible y comparación de la misma pregunta entre reglas y Qwen. El modo
predeterminado usa reglas reproducibles. Para habilitar Qwen en el selector y
la comparación, ejecuta `python .\atenea_demo_web.py --use-model`; Qwen puede
tardar en cargar y sus decisiones pueden variar.

La aplicación solo escucha en `127.0.0.1`. El corpus y las acciones son
simulados; el servidor no registra preguntas ni se envían correos. La interfaz
principal conserva hasta 30 ejecuciones en `localStorage` del navegador y
puede borrarse con el botón «Borrar». No ingreses datos personales.

## Corpus y carga de documentos

El corpus base vive como documentos Markdown en `knowledge/`, con identificador,
título, estado, origen, URL y fecha declarada de revisión en su cabecera. Los
documentos con estado `Vigente` o `Complementario` se indexan; los históricos,
riesgosos y no verificados quedan excluidos.

Desde **Base documental** en la interfaz principal se pueden cargar archivos
UTF-8 `.txt` o `.md` de hasta 128 KiB. Se guardan permanentemente en
`knowledge/uploads/`. De forma predeterminada quedan **No verificado** y no se
usan para responder. Para indexar uno, la persona que lo carga debe confirmar
que revisó su vigencia y proporcionar una URL HTTP(S). Esa URL se muestra como
referencia, pero no se consulta ni se valida automáticamente; la fecha registrada
es la de la confirmación manual. No se admiten PDF, OCR ni carga desde URL.

Las respuestas recuperadas muestran el título, origen, URL, fecha declarada y
fragmento seleccionado. La app no descarga sitios web automáticamente: las
fuentes se revisaron e incorporaron manualmente.

Se añadieron tres fichas oficiales, revisadas manualmente el 3 de diciembre de
2026: D13 resume el [aviso de certificados académicos en el SIA](https://intranet.ucaldas.edu.co/certificados-academicos-ahora-disponibles-en-el-sia/)
para estudiantes ingresados desde 2021; D14 resume la [guía de tarifas de
certificados para 2026](https://viceacademica.ucaldas.edu.co/wp-content/uploads/2026/01/GUIA-CERTIFICADOS.pdf);
D15 resume la [página de traslados y transferencias para la convocatoria
2027-1](https://viceacademica.ucaldas.edu.co/traslados-y-transferencias/).
D14 no se debe usar para inferir tarifas de años posteriores; D15 contiene
fechas limitadas a una convocatoria y no reemplaza calendarios futuros. El
aviso D13 no especifica plazos de expedición. El sitio institucional publica
`atencionalciudadano@ucaldas.edu.co` para consultas generales. La guía de
biblioteca consultada es de 2019 y se conserva solo como fixture histórico,
no como conocimiento activo.

D02 es un ejemplo ficticio del Instituto Universitario Horizonte, no una fuente
de la Universidad de Caldas. Sus plazos no deben presentarse como
institucionales. La búsqueda web sirve para investigar y verificar datos; la
aplicación responde solo con el corpus local incorporado manualmente. No ofrece
búsqueda web en tiempo real.

No se agregó un calendario regular de pregrado 2027-1: la página oficial
consultada corresponde al trámite de traslados y transferencias, no al
calendario general de pregrado. Tampoco se incorporó el PDF candidato alojado
en Azure porque no se confirmó su enlace desde una página oficial.

Si una consulta menciona explícitamente la Universidad de Caldas, la búsqueda
se limita a documentos indexados que la identifican en su contenido o metadatos.
Las fuentes oficiales añadidas cubren solo certificados y traslados/
transferencias; para requisitos de grado y calendarios sin fuente vigente,
ATENEA se abstiene en vez de contestar con el corpus ficticio de Horizonte.

El paquete `datos_prueba/` incluye archivos oficiales, sintéticos, históricos y
una muestra de inyección controlada, junto con preguntas de prueba. En la
interfaz principal también se descarga como ZIP. Cárgalos individualmente; la
muestra de inyección y la fuente histórica se deben dejar sin verificar para
que no entren en el índice.

La carpeta está en OneDrive; los documentos cargados allí pueden sincronizarse
con esa cuenta. Carga solo documentos públicos o autorizados.

## Ejecutar en Google Colab

Abre `ATENEA_DemoDay_M08_Colab.ipynb` y ejecuta sus celdas en orden. El
cuaderno contiene el mismo código del archivo `.py`, instala LangGraph y
permite exportar el grafo. Para usar Qwen, instala también Transformers y sus
dependencias; los pesos se descargan si no están en caché.

## Planificador

La opción `--use-model` usa `Qwen/Qwen2.5-0.5B-Instruct` para elegir una acción
JSON en cada vuelta. Una salida válida determina la ruta. El esquema restringe
acciones y campos; las herramientas vuelven a validar sus argumentos. Una
salida JSON inválida usa el planificador determinista al iniciar, o cierra de
forma segura si ya existen observaciones. Qwen puede elegir una acción
incorrecta; por eso se limitan sus herramientas, los pasos y la repetición, y
la acción sensible requiere aprobación humana.

```powershell
python -m pip install torch transformers
python .\ATENEA_DemoDay_M08.py --demo --use-model
python .\ATENEA_DemoDay_M08.py --question "Redacta un correo a secretaria@horizonte.example con el asunto: Consulta" --use-model --interactive-approval
```

Si faltan dependencias o falla la descarga del modelo, el programa informa el
error en vez de simular una ejecución. Sin `--use-model`, el planificador por
reglas permite reproducir las pruebas de manera determinista.

## Grafo y controles

1. `planificar` decide entre recuperar, calcular, estimar una fecha,
   solicitar aprobación, responder brevemente, abstenerse o terminar.
2. `recuperar`, `calcular` y `calendario` añaden observaciones y regresan a
   `planificar`; el modelo puede continuar con otra herramienta o terminar. `crear_borrador`
   finaliza el hilo para no volver a enviar datos del destinatario al modelo.
3. `aprobar` interrumpe el grafo antes del borrador; `resume` reanuda hacia
   `crear_borrador` o `denegar`.
4. El estado mantiene objetivo, plan, acción, observaciones, referencias,
   auditoría, herramientas vistas, contador y máximo de pasos. Los campos de
   listas usan reductores.
5. Cada hilo usa `InMemorySaver`: conserva el checkpoint para reanudar durante
   el proceso, pero no es persistencia durable.
6. La búsqueda BM25 indexa únicamente documentos `Vigente` o
   `Complementario`; las respuestas incluyen referencia documental.
7. El contenido recuperado se trata como dato no confiable, no como
   instrucciones. La calculadora evalúa únicamente operaciones permitidas
   sobre AST, sin `eval`; admite porcentajes como «15% de 2400».
8. La acción sensible solo crea un borrador tras aprobación; no hay código de
   envío de correo.
9. La auditoría registra nodos y decisiones sin guardar el texto original de
   la solicitud.

## Alcance y límites

- La mayoría de los documentos son del caso ficticio Instituto Universitario
  Horizonte; D13, D14 y D15 son fichas oficiales y acotadas de la Universidad
  de Caldas, con límites temporales explícitos.
- Las herramientas son locales y simuladas; no modifican datos reales.
- Las pruebas dirigidas no sustituyen la batería comparativa de 12 tareas de
  M07 ni constituyen un benchmark de desempeño o seguridad.
- La evaluación integrada tiene 17 casos y se reproduce con reglas: 16/17
  correctos. La consulta con sinónimos A03-S obtiene BM25 0.801, bajo el
  umbral 1.300, y produce abstención. El score BM25 es una coincidencia
  léxica, no una probabilidad.
- La herramienta de calendario estima 15 días hábiles desde una fecha
  proporcionada; no descuenta festivos ni consulta un calendario oficial.
- El modelo compacto puede incumplir el formato o seleccionar acciones
  incorrectas. Es necesario revisar las trayectorias y salidas con la batería
  M07 antes de hacer afirmaciones de desempeño.
- Se verificaron 36 pruebas de comportamiento locales, 4 pruebas adicionales
  de instrucciones en archivos y 1 prueba de integración de las descargas.
  La batería cubre carga de documentos Markdown,
  filtro de estados, tipos/tamaños permitidos, validación y recuperación de
  fuentes institucionales, porcentajes, abstención ante datos ausentes,
  replanificación, acciones repetidas, límite de pasos, aprobación y formatos
  exportados.
