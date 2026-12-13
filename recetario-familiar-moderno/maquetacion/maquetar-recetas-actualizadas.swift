import AppKit
import PDFKit
import CoreImage
struct Entry:Codable {let title:String;let old:Int?;let new:String?;let section:String?}
struct Group:Codable {let name:String;let recipes:[Entry]}
struct R:Codable {let title:String;let ingredients:String;let preparation:String;let note:String;let origin:String?;let key:String?}
struct Item {let kind:String;var title:String="";var group:String="";var old:Int=0;var key:String="";var category:String="";var secondTitle:String="";var secondKey:String=""}
let root=URL(fileURLWithPath:#filePath).deletingLastPathComponent().deletingLastPathComponent()
let groups=try JSONDecoder().decode([Group].self,from:Data(contentsOf:root.appendingPathComponent("datos/grupos-nueva-edicion-parcial.json")))
let carmen=try JSONDecoder().decode([R].self,from:Data(contentsOf:root.appendingPathComponent("datos/recetas-carmen-nuevas.json")))
let partial=try JSONDecoder().decode([R].self,from:Data(contentsOf:root.appendingPathComponent("datos/recetas-cotejadas-parciales.json")))
// Use the checked-in base if the working copy was removed, without restoring deleted files.
let originalURL = root.appendingPathComponent("recetario-familiar-por-personas.pdf")
let old: PDFDocument = {
 if let d = PDFDocument(url: originalURL) { return d }
 let process = Process(); process.executableURL = URL(fileURLWithPath:"/usr/bin/git")
 process.currentDirectoryURL = root
 process.arguments = ["show", "d2e2039:recetario-familiar-moderno/recetario-familiar-por-personas.pdf"]
 let pipe = Pipe(); process.standardOutput = pipe
 try! process.run(); let data = pipe.fileHandleForReading.readDataToEndOfFile(); process.waitUntilExit()
 guard process.terminationStatus == 0, let d = PDFDocument(data:data) else { fatalError("No se encuentra el PDF base") }; return d
}()
let maribel=try JSONDecoder().decode([R].self,from:Data(contentsOf:root.appendingPathComponent("datos/recetas-maribel-cotejadas.json")))
let imgJuse=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustracion-patatas-chafadas-juse.png"))!
let img19=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-crema-ensaladas-y-ceviche-blanco.png"))!
let img18=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-arroz-y-gazpachos-blanco.png"))!
let img17=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-migas-y-reposteria-blanco.png"))!
let img16=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-tortitas-y-recetas-familiares-blanco.png"))!
let img15=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-cocido-y-postres-blanco.png"))!
let img14=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-quiche-potaje-y-galletas-blanco.png"))!
let img13=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-salmon-pescado-y-ternera-blanco.png"))!
let img12=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-arroz-pavo-y-dulces-blanco.png"))!
let img11=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-arroz-coca-y-postres-blanco.png"))!
let img10=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-platos-maribel-nuevos-blanco.png"))!
let img9=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-recetas-familia-nuevas-blanco.png"))!
let img8=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-guisos-y-curry.png"))!
let img7=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-maribel-ensaladas-pescados.png"))!
let img6=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-maribel-cremas-y-postres.png"))!
let img5=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-maribel-nuevas.png"))!
let img4=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-maribel-postres.png"))!
let img3=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-maribel-principales.png"))!
let img2=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-maribel-entrantes.png"))!
let img=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/ilustraciones-recetas-cotejadas.png"))!
let rust=NSColor(calibratedRed:0.66,green:0.27,blue:0.16,alpha:1),olive=NSColor(calibratedRed:0.35,green:0.4,blue:0.24,alpha:1)
func f(_ n:String,_ z:CGFloat)->NSFont{NSFont(name:n,size:z) ?? NSFont.systemFont(ofSize:z)}
func text(_ s:String,_ r:NSRect,_ font:NSFont,_ color:NSColor = .black){(s as NSString).draw(in:r,withAttributes:[.font:font,.foregroundColor:color])}
let recipesByKey=Dictionary(uniqueKeysWithValues:maribel.compactMap { recipe in recipe.key.map { ($0,recipe) } })
func compactIngredients(_ s:String)->String {s.components(separatedBy:.newlines).filter{!$0.isEmpty}.joined(separator:" · ")}
func height(_ s:String,_ width:CGFloat,_ font:NSFont)->CGFloat {ceil((s as NSString).boundingRect(with:NSSize(width:width,height:2000),options:[.usesLineFragmentOrigin,.usesFontLeading],attributes:[.font:font]).height)}
func fitsPair(_ entry:Entry)->Bool {
 guard let key=entry.new,let recipe=recipesByKey[key],!recipe.preparation.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty,recipe.note.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty else{return false}
 let body=f("Baskerville",11.5)
 return height(recipe.title,425,f("Baskerville",20)) <= 25 && height(compactIngredients(recipe.ingredients),245,body) <= 76 && height(recipe.preparation,425,body) <= 75
}
let indexRows=groups.reduce(1) { total,g in total + 1 + g.recipes.count + Set(g.recipes.compactMap{$0.section}).count }
let indexPageCount=(indexRows+19)/20
var pages=[Item(kind:"old",old:1),Item(kind:"blank")]+Array(repeating:Item(kind:"index"),count:indexPageCount)
for g in groups {
 while (pages.count+1)%2 != 0 {pages.append(Item(kind:"blank"))}
 pages.append(Item(kind:"blank"));pages.append(Item(kind:"section",title:g.name))
 var used=Set<Int>()
 for (i,r) in g.recipes.enumerated() {
  if used.contains(i) {continue}
  if fitsPair(r), let j=((i+1)..<g.recipes.count).first(where:{ candidate in
   !used.contains(candidate) && g.recipes[candidate].section == r.section && fitsPair(g.recipes[candidate])
  }) {
   let other=g.recipes[j];used.insert(j)
   pages.append(Item(kind:"double",title:r.title,group:g.name,key:r.new ?? "",category:r.section ?? "",secondTitle:other.title,secondKey:other.new ?? ""))
  } else {pages.append(Item(kind:r.old == nil ? "new" : "old",title:r.title,group:g.name,old:r.old ?? 0,key:r.new ?? "",category:r.section ?? ""))}
 }
}
while (pages.count+1)%2 != 0 {pages.append(Item(kind:"blank"))};pages.append(Item(kind:"blank"));pages.append(Item(kind:"section",title:"Para escribir a mano"));for i in 40...51 {pages.append(Item(kind:"old",old:i))};if pages.count%2 != 0 {pages.append(Item(kind:"blank"))}
var indexed:[(title:String,page:Int,kind:String)]=[]
var previousCategory=""
for (i,p) in pages.enumerated(){
 if p.kind == "section" {indexed.append((p.title,i+1,"section"));previousCategory=""}
 else if p.kind == "new" || p.kind == "double" || (p.kind == "old" && !p.title.isEmpty) {
  if p.category != previousCategory && !p.category.isEmpty {indexed.append((p.category,0,"category"));previousCategory=p.category}
  indexed.append((p.title,i+1,"recipe"))
  if p.kind == "double" {indexed.append((p.secondTitle,i+1,"recipe"))}
 }
}
let slices=stride(from:0,to:indexed.count,by:20).map { Array(indexed[$0..<min($0+20,indexed.count)]) }
assert(slices.count==indexPageCount)
final class View:NSView {
 let item:Item;let num:Int
 init(_ item:Item,_ num:Int){self.item=item;self.num=num;super.init(frame:NSRect(x:0,y:0,width:540,height:666))};required init?(coder:NSCoder){fatalError()};override var isFlipped:Bool {true}
 func art(_ i:Int,_ isNew:Bool=false,_ artBox:NSRect?=nil,_ overrideKey:String?=nil){
  let standaloneKeys:Set<String> = ["patatas_gracia","ensalada_berasategui","quiche_verduras_instagram","gazpacho_pepino","flan_cafe","bizcocho_vaso_limon","foie_cecina","chips_platano","torta_manzana","solomillo_naranja","berenjenas","ensalada_pollo","crema_maiz","pechugas_uvas"]
  if isNew && standaloneKeys.contains(overrideKey ?? item.key),let image=NSImage(contentsOf:root.appendingPathComponent("ilustraciones/detalle-\(overrideKey ?? item.key).png")) {
   let box=artBox ?? NSRect(x:300,y:150,width:185,height:135);let scale=min(box.width/image.size.width,box.height/image.size.height)
   let w=image.size.width*scale,h=image.size.height*scale
   image.draw(in:NSRect(x:box.midX-w/2,y:box.midY-h/2,width:w,height:h),from:.zero,operation:.sourceOver,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high]);return
  }
  if isNew && i>=99 {fatalError("Falta la ilustración individual de \(overrideKey ?? item.key)")}
  if isNew && i==34 {imgJuse.draw(in:artBox ?? NSRect(x:305,y:155,width:170,height:125),from:.zero,operation:.sourceOver,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high]);return};let img=isNew ? (i>=95 ? img19 : i>=91 ? img18 : i>=85 ? img17 : i>=79 ? img16 : i>=74 ? img15 : i>=68 ? img14 : i>=62 ? img13 : i>=56 ? img12 : i>=50 ? img11 : i>=44 ? img10 : i>=38 ? img9 : i>=35 ? img8 : i>=26 ? img7 : i>=22 ? img6 : i>=16 ? img5 : i>=10 ? img4 : i>=4 ? img3 : img2):img;let idx=isNew && i>=95 ? i-95 : isNew && i>=91 ? i-91 : isNew && i>=85 ? i-85 : isNew && i>=79 ? i-79 : isNew && i>=74 ? i-74 : isNew && i>=68 ? i-68 : isNew && i>=62 ? i-62 : isNew && i>=56 ? i-56 : isNew && i>=50 ? i-50 : isNew && i>=44 ? i-44 : isNew && i>=38 ? i-38 : isNew && i>=35 ? i-35 : isNew && i>=26 ? i-26 : isNew && i>=22 ? i-22 : isNew && i>=16 ? i-16 : isNew && i>=10 ? i-10 : isNew && i>=4 ? i-4:i;let rows:CGFloat=isNew && i>=91 ? 2 : isNew && i>=38 ? 3 : isNew && i>=26 && i<34 ? 4 : isNew && i>=4 && i<22 ? 3:2;let rendered=img;let sz=rendered.size;let cw=sz.width/2,ch=sz.height/rows;var source=NSRect(x:CGFloat(idx%2)*cw,y:sz.height-CGFloat(idx/2+1)*ch,width:cw,height:ch)
  // Trim only the narrow outside borders of individual contact-sheet cells.
  if isNew && (0...3).contains(i) {source=source.insetBy(dx:cw*0.035,dy:ch*0.045)}
  if isNew && (79...84).contains(i) {source=source.insetBy(dx:cw*0.025,dy:ch*0.055)}
  if isNew && [28,30,31].contains(i) {source.size.height -= ch*0.05}
  if isNew && [13,18,19,23,52,53,68,71].contains(i) {source.origin.y += ch*0.06;source.size.height -= ch*0.06}
  if isNew && [14,20,87].contains(i) {source.size.width -= cw*0.05}
  rendered.draw(in:artBox ?? NSRect(x:305,y:155,width:170,height:125),from:source,operation:.sourceOver,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])}
 func drawCompact(_ key:String,_ y:CGFloat){
  guard let r=recipesByKey[key],let index=maribel.firstIndex(where:{$0.key == key}) else {fatalError("Falta la receta \(key)")}
  let original = index == 34 ? "Juse · 4 personas" : (index == 35 || index == 36) ? "Belén" : index == 29 ? "Martín Berasategui" : (index == 21 || index == 23) ? "Prima Paqui" : (index < 38 ? "Maribel" : (r.origin ?? "Maribel"))
  let origin=original.replacingOccurrences(of:"Mamá · Belén",with:"Belén").replacingOccurrences(of:"Otros · ",with:"")
  text(r.title,NSRect(x:55,y:y,width:430,height:28),f("Baskerville",20),rust)
  text("\(item.category) · \(origin)",NSRect(x:58,y:y+30,width:425,height:17),f("Helvetica",8.5),olive)
  text("Ingredientes",NSRect(x:58,y:y+53,width:245,height:20),f("Baskerville-SemiBold",13.5),olive)
  text(compactIngredients(r.ingredients),NSRect(x:58,y:y+75,width:245,height:80),f("Baskerville",11.5))
  art(index,true,NSRect(x:325,y:y+52,width:150,height:105),key)
  text("Preparación",NSRect(x:58,y:y+161,width:420,height:20),f("Baskerville-SemiBold",13.5),olive)
  text(r.preparation,NSRect(x:58,y:y+183,width:425,height:80),f("Baskerville",11.5))
 }
 override func draw(_ dirtyRect:NSRect){NSColor.white.setFill();bounds.fill();if item.kind=="blank" {return}
 if item.kind=="double" {
  drawCompact(item.key,25);drawCompact(item.secondKey,325)
  olive.withAlphaComponent(0.35).setStroke();let rule=NSBezierPath();rule.lineWidth=0.5;rule.move(to:NSPoint(x:58,y:312));rule.line(to:NSPoint(x:482,y:312));rule.stroke()
  text("\(num)",NSRect(x:263,y:625,width:30,height:18),f("Baskerville",10),rust);return
 }
 if item.kind=="section" {text("RECETAS DE NUESTRA FAMILIA",NSRect(x:85,y:118,width:400,height:20),f("Helvetica",10),olive);text(item.title,NSRect(x:85,y:175,width:400,height:90),f("Baskerville",item.title.count>38 ? 20 : item.title.count>20 ? 23 : 36),rust);text("Sabores para compartir",NSRect(x:85,y:275,width:400,height:30),f("Baskerville-Italic",16),olive);text("Espacio para la fotografía",NSRect(x:120,y:390,width:300,height:30),f("Baskerville-Italic",14),olive);return}
 if item.kind=="index" {text(num==3 ? "Índice":"Índice · continuación",NSRect(x:58,y:45,width:430,height:50),f("Baskerville",32),rust);let rows=slices[num-3];for (j,row) in rows.enumerated(){let y:CGFloat=105+CGFloat(j)*25;let heading=row.kind=="section", category=row.kind=="category";text(row.title,NSRect(x:heading ? 60:category ? 70:85,y:y,width:350,height:21),f(heading ? "Baskerville-SemiBold":category ? "Baskerville-Italic":"Baskerville",heading && row.title.count>40 ? 9.5 : heading ? 12:11),heading || category ? olive:.black);if row.page>0 {text("\(row.page)",NSRect(x:455,y:y,width:35,height:20),f("Baskerville",12),rust)}};return}
 let key=item.key;var title=item.title,origin=item.group,ingredients="",prep="",note="",illustration=0
 if key=="filetes" {origin="Carmen";let r=carmen[0];ingredients=r.ingredients;prep=r.preparation;illustration=3}
 if key=="cocido" {origin="Carmen";let r=carmen[1];ingredients=r.ingredients;prep=r.preparation;note=r.note;illustration=3}
 if key=="pimientos" {origin="Maribel";let r=partial[3];ingredients=r.ingredients;prep=r.preparation;illustration=1}
 if key=="carpaccio" {let r=partial[4];title=item.title;origin="Otros · Instagram";ingredients=r.ingredients;prep=r.preparation;note="";illustration=2}
 if key=="ajo" {title=item.title;origin="Otros · Maribel, Loreto y Manolo";ingredients="Maribel: 150 g de almendras; 100 g de miga de pan; 300 g de melón; aceite de oliva; vinagre de Jerez; 1 ajo.\\n\\nLoreto: alioli; 1 tomate; melón; miga de pan.\\n\\nManolo: 1 melón; ¼ de nata líquida o leche evaporada; ½ pastilla de caldo de pollo; sal.".replacingOccurrences(of:"\\n",with:"\n");prep="Loreto: preparar el alioli y batirlo con el tomate, el melón y la miga de pan. Las notas no incluyen los pasos de las otras dos variantes.";note="PREPARACIONES INCOMPLETAS EN LAS NOTAS";illustration=0}
 let maribelKeys=["verde","cerezas","piquillo","causa","mero","escabeche","sardinas","sashimi","marmitako","musaka","bizcocho_trad","bizcocho_yogur","flan_cafe","bizcocho_zanahoria","helado_limon","arroz_leche","pan_espelta","pollo_horno","bizcocho_fresas","cordiales","pudin_nueces","bunuelos_paqui","mousse_melocoton","sorbete_paqui","crema_coliflor","tomate_encarna","ensalada_mercat","ensalada_alcachofas","ensalada_brevas","ensalada_berasategui","rodaballo","pastel_boqueron","bacalao_vizcaina","sopa_almendras","patatas_juse","potaje_blanco_belen","lentejas_belen","pollo_curry","potaje_garbanzos_belen","arroz_bacalao_belen","tortas_calabaza_gracia","pisto_tia_paqui","patatas_gracia","pularda_carmen","almejas_pimenton","musaka_carne","solomillo_azucar","manitas_cerdo","lomo_orza","atun_escabeche","arroz_costra_rosario","coca_mollitas","monas_patata","tarta_abuela","tarta_turron","tiramisu_maribel","arroz_bogavante_encarna","pavo_navidad","bizcocho_higos_berasategui","coca_maria","tonas_maribel","bizcocho_pina_pilar","huevos_salmon","sopa_bocata_jamon","pastel_salmon_espinacas","pastel_rape","ternera_berasategui","solomillo_hojaldre","tarta_queso_vina","quiche_verduras_instagram","gazpacho_pepino","puntillitas","potaje_acelgas_belen","galletas_belen","cocido_belen","patatas_carne_belen","masa_aurora","bizcocho_vaso_limon","vaso_tricolor_pilar","tortitas_platano","galletas_avena_platano","helado_turron","sepia_canela","sopa_menudillos_belen","bizcocho_gracia","magdalenas_pepita","migas_pan_maribel","rollos_vino_gracia","tiramisu_panettone","tocino_limon","pastel_teresa_zaplana","arroz_banda_salmorreta","gazpacho_albaricoque","gazpacho_sandia","sardinas_hinojo","coliflor_berasategui","espinacas_feta","ensalada_alubias","ceviche_langostinos","foie_cecina","chips_platano","torta_manzana","solomillo_naranja","berenjenas","ensalada_pollo","crema_maiz","pechugas_uvas"]
 let newIndex=maribelKeys.firstIndex(of:key)
 if let index=newIndex {let r=maribel[index];origin=key == "patatas_juse" ? "Juse · 4 personas" : (key == "potaje_blanco_belen" || key == "lentejas_belen") ? "Belén" : key == "ensalada_berasategui" ? "Martín Berasategui" : (key == "bunuelos_paqui" || key == "sorbete_paqui") ? "Prima Paqui" : "Maribel";if index >= 38 {origin=r.origin ?? origin};ingredients=r.ingredients;prep=r.preparation;note=r.note;illustration=index}
 text(title,NSRect(x:55,y:48,width:430,height:44),f("Baskerville",title.count>27 ? 19 : title.count>23 ? 22 : 30),rust);let cleanOrigin = origin.replacingOccurrences(of:"Mamá · Belén",with:"Belén").replacingOccurrences(of:"Otros · ",with:"")
 let subtitle = item.category.isEmpty ? cleanOrigin : "\(item.category) · \(cleanOrigin)"
 text(subtitle,NSRect(x:58,y:98,width:425,height:25),f("Helvetica",9),olive)
 text("Ingredientes",NSRect(x:58,y:137,width:220,height:25),f("Baskerville-SemiBold",17),olive);art(illustration,newIndex != nil)
 let len=ingredients.count;let z:CGFloat=len>400 ? 10.1:len>220 ? 11:12
 text(ingredients,NSRect(x:58,y:170,width:235,height:210),f("Baskerville",z));text("Preparación",NSRect(x:58,y:390,width:420,height:28),f("Baskerville-SemiBold",17),olive)
 text(prep,NSRect(x:58,y:425,width:425,height:148),f("Baskerville",prep.count>500 ? 10.5:12));if !note.isEmpty {text(note,NSRect(x:58,y:587,width:425,height:30),f("Baskerville-Italic",9.5),rust)};text("\(num)",NSRect(x:263,y:625,width:30,height:18),f("Baskerville",10),rust)
 }
}
let out=PDFDocument()
for (i,item) in pages.enumerated(){
 if item.kind=="old" {
  guard let source=old.page(at:item.old-1), let page=source.copy() as? PDFPage else {fatalError()}
  if !item.title.isEmpty {
   let lines=source.selection(for:source.bounds(for:.mediaBox))?.selectionsByLine() ?? []
   let metas=lines.filter { line in
    let v=(line.string ?? "").uppercased()
    return v.hasPrefix("ENTRANTES ·") || v.hasPrefix("PLATOS PRINCIPALES ·") || v.hasPrefix("POSTRES ·")
   }
   if let first=metas.first {
    let y=first.bounds(for:source).minY
    var who = item.group.contains("Belén") ? "Belén" : item.group.contains("Teresa") ? "Teresa" : item.group.contains("Almansa") ? ((source.string ?? "").contains("Tía Maruja") ? "Tía Maruja" : "Tía Gracia") : item.group
    if (source.string ?? "").contains("4 personas") { who += " · 4 personas" }
    let a=PDFAnnotation(bounds:NSRect(x:55,y:y-3,width:435,height:18),forType:.freeText,withProperties:nil)
    a.color = .white;a.fontColor=olive;a.font=f("Helvetica",9);a.alignment = .left;a.contents="\(item.category) · \(who)";page.addAnnotation(a)
   }
  }
  if item.old != 1 {let a=PDFAnnotation(bounds:NSRect(x:241,y:20,width:58,height:23),forType:.freeText,withProperties:nil);a.color = .white;a.fontColor=rust;a.font=f("Baskerville",10);a.alignment = .center;a.contents="\(i+1)";page.addAnnotation(a)};out.insert(page,at:i)
 }else {let v=View(item,i+1);let data=v.dataWithPDF(inside:v.bounds);out.insert(PDFDocument(data:data)!.page(at:0)!,at:i)}
}
let dest=root.appendingPathComponent("recetario-familiar-recetas-actualizadas.pdf");guard out.write(to:dest) else {fatalError()};print("Páginas:",out.pageCount)
