# Borrador editable de textos

El archivo `../borrador-de-textos-editable.html` permite revisar y editar los textos de 121 recetas en el navegador. Es un **borrador**, no el documento maestro del PDF final.

1. Abre `borrador-de-textos-editable.html` con Edge o Chrome.
2. Busca una receta, haz clic en el título, ingredientes o preparación y escribe los cambios.
3. Usa **Guardar copia editable** para descargar el HTML con tus cambios. Guarda esa copia en la carpeta `recetario-familiar-moderno`, junto al PDF, para que funcionen los enlaces de consulta. Si editas el archivo con Word u otro programa, conserva una copia del HTML.
4. Cada receta incluye un enlace a su página del PDF actual, que es la referencia para comprobarla.

**Limitación importante:** el borrador se ha reunido a partir de varios archivos JSON de trabajo. Algunas correcciones posteriores del PDF no están en esos archivos; por eso hay que cotejar los textos antes de darlos por buenos. Las notas históricas se muestran separadas y pueden no formar parte de la versión final.

El botón de imprimir produce un PDF **solo de revisión de texto**, con otro diseño y sin ilustraciones ni portada. No vuelve a generar el recetario familiar ilustrado y no modifica el PDF original. Para tener un documento maestro que produzca fielmente la edición ilustrada hay que reconstruirlo y cotejarlo con el PDF actual.

`crear_borrador_textos.py` regenera el borrador desde los datos; hacerlo reemplaza el borrador generado, por lo que conviene guardar antes cualquier copia que hayas editado. Los scripts de etapas anteriores se conservan en `../historico-scripts`.
