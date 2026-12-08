import json
from pathlib import Path
R=[]
def add(section,title,origin,ingredients,preparation,note=''):
 R.append(dict(section=section,title=title,origin=origin,ingredients=ingredients.strip(),preparation=preparation.strip(),note=note))
add('Entrantes','Croquetas de bacalao','Receta de mi mamá', '''Pan duro a remojo en agua
Bacalao desalado
1 huevo crudo
Un poco de perejil picado
1 cucharada sopera de harina
Pimienta y nuez moscada
Pan rallado para freírlas''','''La receta conservada recoge los ingredientes, pero no incluye la preparación.''','Pendiente de completar la preparación con la receta familiar.')
add('Entrantes','Croquetas de carne','Mamá', '''Resto de carne de cocido
Pan duro mojado en agua
Pan rallado
Harina, en su caso
Ajo y perejil
Huevo''','''Cortar todo muy pequeño y mezclar con el pan. Poner el huevo, las especias y el pan rallado.''','El texto menciona especias, pero no precisa cuáles ni explica la cocción.')
add('Platos principales','Libro de ternera','Receta de mamá', '''1 libro de ternera abierto y sin nervios
Pimienta y sal
Zumo de limón
2 lonchas gruesas de jamón serrano
Hilo para atarlo
Aceite''','''Poner al principio del libro el jamón entreverado, sal, pimienta y zumo de limón. Enrollarlo, atarlo y ponerlo en la cazuela con aceite, dando vueltas a la carne. El tiempo varía en función del peso: para 2 kg, unas 2 horas.''')
add('Platos principales','Arroz con pie y oreja','Mamá', '''Pie y oreja
Arroz
Aceite y dientes de ajo
Garbanzos
Limón y sal''','''Al comprar el pie y la oreja, ponerles limón y sal; lavarlos en el momento de cocinarlos. Ponerlos en una olla con agua y sal y los garbanzos. Hervir hasta que estén bien hechos, unas 2 horas.
En una cacerola, dorar los ajos en aceite y sofreír el arroz. Añadir el caldo hirviendo. Si los garbanzos son cocidos, incorporarlos 5 minutos antes de apagar el fuego.''','Faltan cantidades y tiempo de cocción del arroz; confirmar si los garbanzos van crudos o cocidos.')
add('Platos principales','Gachamiga','Mamá', '''3 ajos sin pelar
110 ml de aceite
200 g de harina [palabra ilegible: «cuchorros»?]
0,6 de agua [unidad sin indicar]
Salchichas o beicon''','''Freír las salchichas o el beicon en el aceite y apartar. Añadir los ajos y la harina y cocinar unos 2 minutos a fuego suave.
Cuando esté bien dorada, añadir poco a poco el agua. Cuando el aceite [¿salpica o sale?] y las orillas estén hechas, dar vueltas como una tortilla. Aproximadamente 1 hora.''','Confirmar la palabra junto a la harina, la unidad del agua y la indicación sobre el aceite.')
add('Platos principales','Gazpachos manchegos','Mamá, mía y prima Popi · 4 personas', '''½ cebolla morada pequeña, picada o rallada
½ conejo y ½ pollo de campo (5 trozos)
1 cabeza de ajos y 2 hojas de laurel
Tomate frito [cantidad ilegible]
Cúrcuma y azafrán
1 o 2 cucharadas de tomate concentrado [confirmar]
1 torta y media
1 cucharada de tomillo
AOVE''','''Sofreír la carne: primero el pollo; el conejo después [el orden de retirar y añadir necesita confirmación]. Añadir el tomate concentrado, el frito, la cebolla, el tomillo y el agua, y hervir.
Sofreír los gazpachos, añadir el caldo y hervir 5 minutos.
En la nota original aparece: «Pescado: como el arroz y los gazpachos, 5 minutos».''','Confirmar cantidades y pasos, incluidos los ajos, el laurel y el sentido de la nota sobre pescado.')
add('Platos principales','Arroz con pollo','Mamá · 1980 · 4 personas', '''½ pollo
1 tomate rallado
Un trozo de pimiento rojo o verde
Judías verdes y champiñón
Ajos tiernos o secos
Perejil y sal
Cúrcuma o azafrán''','''Sofreír la carne de pollo junto con el tomate, el pimiento […] y las judías. Añadir el agua […] y hervir entre ¾ de hora y 1 hora […].
Poner el arroz sofrito […] tomate rallado y el caldo hirviendo […].''','La fotografía original corta el borde derecho: faltan cantidades y fragmentos de preparación.')
add('Platos principales','Arroz con pescado','Mamá · para 4 y yo', '''½ morrallo fresco / puerros / cebolla
1 sepia fresca
1 filete de atún
Gamba arrocera
Arroz: 1 medida por persona
Caldo: 2 medidas × 4
Tomate rallado y pimiento rojo''','''Sofreír el tomate y hacer el caldo, previamente sofriendo puerros, cebolla […] morrallo, y hervir en olla […] adicional 1 hora, en exprés […].
Sofreír la sepia, el pimiento y el tomate, y reservar. Después, en el paellero, sofreír [tomate] y el arroz. Añadir el caldo colado.''','La fotografía original está cortada: confirmar cantidades, tiempos y cuándo añadir el pescado y la gamba.')
add('Platos principales','Arroz tonto','Mamá', '''Arroz
Caldo de cocido: doble cantidad que de arroz
Garbanzos y carne del cocido
Tomate para sofreír
Ajos y aceite
Opcional: pimiento rojo o verde y ajos tiernos''','''Sofreír el tomate. Mientras, calentar el caldo con los garbanzos hasta que hierva.
Añadir el arroz al tomate sofrito; cuando esté más o menos, incorporar el caldo hirviendo, la carne y los garbanzos. Cocinar 16 minutos. Se pueden añadir pimientos y ajos tiernos.''')
add('Platos principales','Redondo de ternera','Mamá', '''1 redondo con 3 incisiones
Beicon muy fino
Cebollas
1 tomate
Zanahorias («carotas»)''','''Introducir el beicon en los agujeros, atar el redondo y sofreír con la cebolla ya sofrita. Añadir el tomate y las zanahorias.
Cocer ¾ de hora. Dejar enfriar y filetear. Pasar la salsa por el chino.''','La receta no especifica cantidades ni líquido de cocción.')
add('Platos principales','Pelotas Teresa','Mi suegra · notas de tía Carmen', '''½ kg de ternera
½ kg de pollo o pavo
1 blanco [confirmar]
1 longanizita
Tocino con veta de jamón
Ralladura y zumo de 1 limón
2 huevos y 1 puñado de piñones
Ajos laminados y perejil
Miga de pan de hogaza mojada en agua
Canela, pimienta y clavo''','''Darles forma. Echarlas a la olla cuando estén las patatas.
Si se compran hechas, la tía Carmen recomienda añadir 1 trozo de pavo picado, ¼ de pechuga de pollo picado y ¼ de tocino ibérico. No añadir más huevo: las endurece y aprieta.''','Confirmar qué es «1 blanco», las unidades de las cantidades de la nota y los pasos que faltan.')
add('Postres','Flan de huevo','Tía Maruja', '''½ l de leche
4 huevos
4 cucharadas soperas de azúcar''','''Mezclar la leche con el azúcar hasta que se diluya. Batir los huevos, mezclarlos con la leche y repartir en las flaneras.
Cocinar al baño maría: poner agua en la cacerola y, cuando empiece a hervir, contar 8 minutos.''','Comprobar el tiempo y que el flan esté cuajado antes de servir.')
add('Postres','Buñuelos de viento','Mamá', '''150 g de harina de trigo común
250 ml de agua
4 huevos grandes o M
50 g de mantequilla
5 g de sal
10 g de levadura química
50 g de azúcar para rebozar
Piel de limón y aceite para freír''','''La masa también sirve para profiteroles. Verter el agua en un cazo, añadir 2 cortezas de limón y la mantequilla. Dejar que se funda e infusione la cáscara; retirarla.
Añadir la harina mezclada con la levadura e integrar, con el calor residual, los huevos uno a uno y poco a poco. Freír en abundante aceite caliente […]; se dan la vuelta solos […] veces, cuando estén dorados […].''','El final está cortado y la nota no indica cuándo se añade la sal.')
add('Postres','Pudin de manzanas','Tía Gracia', '''Pan del día anterior en rebanadas muy finas
2 manzanas
5 huevos
½ l de leche
Azúcar tostada y un poco de agua''','''Tostar el azúcar con un poco de agua en una cazuela. Añadir 2 copas de manzanas a láminas y 1 de pan, hasta un grosor de 4 cm.
Añadir los 5 huevos batidos mezclados con la leche. Poner a fuego abierto y, cuando esté caliente, bajar al mínimo durante 1 hora. Pasar a la fuente y guardar en la nevera 2 días. Servir muy frío.''','Confirmar si «copas» significa capas y la cantidad de azúcar.')
p=Path('/Users/marmota/Documents/Recetario-previsualizaciones/recetario-familiar-moderno')
(p/'recetas-familiares.json').write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding='utf8')
print(len(R), {s:sum(r['section']==s for r in R) for s in ['Entrantes','Platos principales','Postres']})
