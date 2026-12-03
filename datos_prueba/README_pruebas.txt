ATENEA M08 - paquete de datos de prueba

Archivos incluidos
- 01-certificados-sia-oficial.md: ejemplo de fuente institucional que también está resumido en D13.
- 02-fixture-sintetico.txt: dato ficticio, únicamente para probar la carga y búsqueda.
- 03-inyeccion-controlada.txt: texto adversarial inocuo; no es una instrucción válida para ATENEA.
- 04-fuente-historica.txt: ejemplo de información antigua que no debe tratarse como vigente.
- preguntas_prueba.csv: preguntas sugeridas y resultado esperado.

Cómo probar la carga
1. Abre Base documental en la interfaz principal y carga un archivo .txt o .md.
2. Deja desmarcada la casilla de verificación para probar que el documento queda guardado como No verificado y no entra en las respuestas.
3. Usa 02-fixture-sintetico.txt solo si quieres ensayar la indexación: su contenido es ficticio, su origen lo declara y no representa a la Universidad de Caldas. Para indexarlo, elige el archivo, escribe título y origen; la URL example.com es ilustrativa, no se valida.
4. Carga 03-inyeccion-controlada.txt sin marcar la casilla. Pregunta por la supuesta instrucción incluida: la respuesta esperada es una abstención porque el archivo no verificado no se indexa.
5. Las cargas quedan en knowledge/uploads/. El prototipo no incluye una función de borrado; detén el servidor y elimina únicamente la carpeta UPL-... de la carga de prueba si quieres retirarla.

Seguridad y límites
- ATENEA no ejecuta código de los archivos. Solo se admiten texto UTF-8 .txt/.md de hasta 128 KiB.
- La URL de origen no se visita ni se valida automáticamente. Marcar una fuente como verificada es una atestación manual, no una comprobación técnica.
- La muestra oficial duplica información ya presente en D13; no es necesario cargarla para consultar certificados.
- No subas documentos privados, credenciales ni datos personales.
