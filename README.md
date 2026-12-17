# Recetario familiar ilustrado

Un proyecto de recetario que combina recetas familiares con ilustraciones de aspecto artesanal y dos propuestas editoriales: una moderna y otra tradicional. Incluye maquetas, imágenes de referencia, archivos editables, recursos gráficos y notas de diseño.

## Previsualización de los recetarios

Dos propuestas visuales exploran el mismo proyecto: una de estilo tradicional, con papel cálido y adornos de aire antiguo, y otra moderna, más despejada.

| Modelo tradicional | Modelo moderno |
| --- | --- |
| ![Primera propuesta de recetario tradicional con dibujos de ingredientes y utensilios](modelo-tradicional.png) | ![Primera propuesta de recetario moderno con recetas ilustradas](modelo-moderno.png) |

### Recetario familiar moderno

Estas imágenes muestran páginas del PDF actual: la portada, una portada de sección, recetas familiares y una página reservada para nuevas recetas.

| Portada | Entrantes |
| --- | --- |
| ![Portada del recetario familiar moderno](previsualizaciones/familiar-portada.png) | ![Portada de la sección Entrantes](previsualizaciones/familiar-entrantes.png) |

| Gachamiga | Gazpachos manchegos |
| --- | --- |
| ![Página de la receta familiar de gachamiga](previsualizaciones/familiar-gachamiga.png) | ![Página de gazpachos manchegos con su cuchara de madera](previsualizaciones/familiar-gazpachos.png) |

| Flan de huevo | Páginas para escribir |
| --- | --- |
| ![Página de flan de huevo de la tía Maruja](previsualizaciones/familiar-flan.png) | ![Página para añadir recetas a mano](previsualizaciones/familiar-notas.png) |

### Ilustraciones de ingredientes

Los dibujos de la versión familiar representan platos, ingredientes y utensilios con una textura inspirada en los lápices de colores y las ceras.

![Ilustraciones de entrantes y platos principales](recetario-familiar-moderno/ilustraciones/ilustraciones-entrantes-y-principales.png)

![Ilustraciones de platos principales, postres y utensilios](recetario-familiar-moderno/ilustraciones/ilustraciones-principales-y-postres.png)

## Recetario familiar moderno

Las dos ediciones est?n en PDF A4. Las recetas se agrupan por familia o cap?tulo y se ordenan en entrantes, platos principales y postres.

- **Bel?n.** Incluye una selecci?n de seis recetas de la Vega Baja y p?ginas para completar a mano en ?Mis recetas?. [Ver PDF de Bel?n](recetario-familiar-moderno/recetario-familiar-A4-version-Belen.pdf).
- **Maribel.** Incluye la secci?n de Teresa y el apartado ?Para escribir a mano?. [Ver PDF de Maribel](recetario-familiar-moderno/recetario-familiar-A4-version-Maribel.pdf).

### Material de trabajo

- [Abrir el borrador editable de textos](recetario-familiar-moderno/borrador-de-textos-editable.html) (para revisar; no regenera todav?a el PDF ilustrado).
- [Instrucciones y limitaciones del borrador](recetario-familiar-moderno/codigo/LEEME.md).
- [Consultar los textos de las recetas incorporadas](recetario-familiar-moderno/datos/recetas-maribel-cotejadas.json) y el [orden del libro](recetario-familiar-moderno/datos/grupos-nueva-edicion-parcial.json).
- [Ver las ilustraciones](recetario-familiar-moderno/ilustraciones/), incluidos los originales y las versiones con fondo blanco.

La carpeta `recetario-familiar-moderno` está organizada en `ilustraciones`, `codigo`, `datos` y `maquetacion`; los PDF permanecen en la carpeta principal. Los datos JSON pueden editarse para preparar cambios posteriores. Las tres últimas recetas de Teresa están en `datos/recetas-teresa-diciembre.json`; el PDF que las incorpora se ha montado a partir de la edición anterior. La generación del PDF actual usa el script Swift de `maquetacion` y requiere macOS; las maquetas HTML corresponden a etapas anteriores y no recogen automáticamente todas las recetas actuales.

## Maquetas y referencias

- [Recetario tradicional con cuatro acabados en PDF](maquetas/recetario-tradicional-cuatro-acabados.pdf) y su [versión editable](maquetas/recetario-tradicional-cuatro-acabados-editable.html).
- [Maqueta moderna anterior en PDF](maquetas/recetario-moderno-v3.pdf) y su [versión editable](maquetas/recetario-moderno-v3-editable.html).
- Primeras propuestas visuales: [tradicional](modelo-tradicional.png), [moderna](modelo-moderno.png), [conjunto tradicional](conjunto-tradicional.png) y [conjunto moderno](conjunto-moderno.png).
- [Propuestas de diseño y revisión editorial](PROPUESTAS-DE-DISENO.md).
- [Ideas para el futuro](maquetas/IDEAS-PARA-EL-FUTURO.txt), como la incorporación de fotografías familiares, notas manuscritas, pequeñas historias y retratos ilustrados a partir de fotografías facilitadas para el proyecto.

La carpeta `maquetas` conserva los recursos, ilustraciones y herramientas de trabajo de las propuestas anteriores. La carpeta `recetario-familiar-moderno` contiene la versión familiar reciente, sus ilustraciones y herramientas de generación. Algunos scripts se hicieron para este ordenador y pueden requerir cambios de rutas o macOS para ejecutarse; ciertas herramientas antiguas hacen referencia a versiones ya eliminadas.

## Estado del proyecto

Los documentos son **maquetas de trabajo**, no archivos definitivos para imprenta. Antes de publicar o imprimir hay que completar y revisar las recetas marcadas, cerrar el diseño y comprobar las especificaciones de producción de la imprenta elegida, incluida la cubierta completa.

Los PDF de gran tamaño se guardan mediante Git LFS. Para descargarlos al clonar o actualizar el repositorio, instala Git LFS y ejecuta `git lfs install` y `git lfs pull`. Los scripts de maquetación que reconstruyen el PDF base necesitan conservar el historial del repositorio.
