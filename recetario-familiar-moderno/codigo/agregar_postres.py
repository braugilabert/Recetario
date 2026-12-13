import json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
p=Path('recetario-familiar-moderno/datos/recetas-familiares.json'); r=json.loads(p.read_text(encoding='utf8'))
new=[
('Sopada','1 litro de leche\n2 sobres de Flan del Niño\nCanela en rama y en polvo\n1 corteza de limón\n1 paquete de galletas Río\n4 cucharadas de azúcar','Calentar la leche con la canela en rama, la corteza de limón y el azúcar hasta que hierva, reservando una taza de leche para diluir el flan.\nAñadir el flan diluido y mezclar. Cuando empiece a espesar, verter en moldes con las galletas troceadas y espolvorear con canela en polvo.',''),
('Plato ligero','Mona de Pascua o magdalenas bizcochadas\n5 huevos\n100 g de azúcar\nLeche y crema de licor\nAnís y canela','Separar las claras de las yemas. Batir las yemas con azúcar y leche; añadir un chorrito de anís y crema de licor al gusto. Montar las claras a punto de nieve con azúcar.\nDesmigar la mona o las magdalenas en un plato y repartir uniformemente la mezcla de yemas por encima. Cubrir con el merengue formando un volcán y espolvorear con canela. Hornear 20 minutos a 150 °C.','Confirmar la cantidad de leche y cómo repartir el azúcar entre las yemas y las claras.'),
('Suflé','1 litro de leche\n2 sobres de Flan del Chino\n3 huevos\nUn chorrito de brandy\n6 cucharadas de azúcar\n10 cucharadas de azúcar para caramelizar\nMagdalenas','Separar las claras de las yemas. Mezclar las yemas con el azúcar, la leche y los sobres de flan; calentar a fuego lento hasta la ebullición. Montar las claras a punto de nieve con azúcar.\nMezclar con las magdalenas y añadir el azúcar caramelizado. Cuando esté frío, guardar en el frigorífico un par de horas para que cuaje.','Confirmar cuándo añadir el brandy y las claras montadas, la cantidad de magdalenas y cómo incorporar el caramelo.'),
('Pan de higo','Higos secos\nAlmendras\nCanela\nMatalahúva\nHarina de maíz','Abrir los higos secos y rellenarlos de almendra, matalahúva y canela. Cerrarlos y aplastarlos colocando peso encima. Cuando estén listos, añadir harina de maíz.','La receta no especifica cantidades ni el tiempo de prensado.')]
for title,ingredients,preparation,note in new:
 if any(x['title']==title for x in r): raise ValueError(title)
 r.append(dict(section='Postres',title=title,origin='Receta familiar',ingredients=ingredients,preparation=preparation,note=note))
p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
