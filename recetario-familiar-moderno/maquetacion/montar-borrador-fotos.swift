import AppKit
import PDFKit
struct Photo: Codable { let section:String; let title:String; let source:String; let text:String; let note:String }
struct Recipe: Codable { let title:String; let origin:String; let ingredients:String; let preparation:String; let note:String }
let root=URL(fileURLWithPath:#filePath).deletingLastPathComponent().deletingLastPathComponent()
let fotos=try JSONDecoder().decode([Photo].self,from:Data(contentsOf:root.appendingPathComponent("datos/borrador-fotos-por-revisar.json")))
let carmen=try JSONDecoder().decode([Recipe].self,from:Data(contentsOf:root.appendingPathComponent("datos/recetas-carmen-nuevas.json")))
let doc=PDFDocument(url:root.appendingPathComponent("recetario-familiar-por-personas.pdf"))!
let rust=NSColor(calibratedRed:0.66,green:0.27,blue:0.16,alpha:1)
let olive=NSColor(calibratedRed:0.35,green:0.4,blue:0.24,alpha:1)
let red=NSColor(calibratedRed:0.72,green:0.05,blue:0.04,alpha:1)
func f(_ s:String,_ n:CGFloat)->NSFont {NSFont(name:s,size:n) ?? NSFont.systemFont(ofSize:n)}
func t(_ s:String,_ r:NSRect,_ font:NSFont,_ color:NSColor = .black){(s as NSString).draw(in:r,withAttributes:[.font:font,.foregroundColor:color])}
final class P:NSView {
 let kind:String;let name:String;let detail:String;let body:String;let imageURL:URL?
 init(_ kind:String,_ name:String,_ detail:String="",_ body:String="",_ imageURL:URL?=nil){self.kind=kind;self.name=name;self.detail=detail;self.body=body;self.imageURL=imageURL;super.init(frame:NSRect(x:0,y:0,width:540,height:666))}
 required init?(coder:NSCoder){fatalError()};override var isFlipped:Bool {true}
 override func draw(_ dirtyRect:NSRect){
  NSColor.white.setFill();bounds.fill()
  if kind == "section" {t("RECETAS DE NUESTRA FAMILIA",NSRect(x:60,y:110,width:420,height:20),f("Helvetica",10),olive);t(name,NSRect(x:60,y:178,width:420,height:60),f("Baskerville",39),rust);t(detail,NSRect(x:60,y:270,width:420,height:110),f("Baskerville-Italic",15),olive);return}
  if kind == "photo" {t("FOTOGRAFÍA ORIGINAL",NSRect(x:40,y:25,width:450,height:18),f("Helvetica",10),olive);t(name,NSRect(x:40,y:47,width:455,height:35),f("Helvetica",9),.darkGray); if let url=imageURL,let img=NSImage(contentsOf:url){let sz=img.size;let scale=min(460/sz.width,550/sz.height);let w=sz.width*scale,h=sz.height*scale;img.draw(in:NSRect(x:(540-w)/2,y:85,width:w,height:h),from:.zero,operation:.sourceOver,fraction:1,respectFlipped:true,hints:[.interpolation:NSImageInterpolation.high])};return}
  t(name,NSRect(x:55,y:42,width:430,height:50),f("Baskerville",25),rust)
  t(detail,NSRect(x:55,y:100,width:430,height:45),f("Helvetica-Bold",10),red)
  t(body,NSRect(x:55,y:154,width:430,height:466),f("Baskerville",11.5),.black)
 }
}
func add(_ view:P){let data=view.dataWithPDF(inside:view.bounds);guard let page=PDFDocument(data:data)?.page(at:0) else {fatalError()};doc.insert(page,at:doc.pageCount)}
add(P("section","Nuevas recetas","Borrador de incorporación. Las lecturas automáticas se acompañan de la fotografía original. Las indicaciones en rojo requieren revisión."))
add(P("section","Carmen","Recetas aportadas por Carmen."))
for r in carmen {
 let parts=["INGREDIENTES\n"+r.ingredients,"PREPARACIÓN\n"+r.preparation,"NOTA\n"+r.note]
 for part in parts { add(P("text",r.title,"",part)) }
}
let groups=["Maribel","Belén","Carmen","Familia Verdú","Teresa","Tía Gracia","Tía Paqui","María","Otros"]
for group in groups {
 let entries=fotos.filter{$0.section==group}
 if entries.isEmpty {if group=="Familia Verdú" {add(P("section",group,"Sección reservada para nuevas recetas."))};continue}
 add(P("section",group,"Fotografías y lecturas preliminares. Comprobar la atribución y las recetas indicadas en rojo."))
 if group == "Maribel" {
  add(P("text","Pimientos asados con boquerones","", "INGREDIENTES\n1 pimiento rojo\n1 pimiento verde\nBoquerones\nAceite de oliva virgen extra\nAjo\nPerejil\n\nPREPARACIÓN\nAsar los pimientos, pelarlos, limpiarlos y cortarlos en tiras. Pasarlos por la sartén y añadir los ajos y los boquerones."))
 }
 if group == "Otros" {
  let ajo = "MARIBEL · AJO BLANCO CON MELÓN\n150 g de almendras; 100 g de miga de pan; 300 g de melón limpio y sin pepitas; aceite de oliva virgen; vinagre de Jerez; 1 diente de ajo.\nLa nota no recoge la preparación.\n\nLORETO · OTRA VERSIÓN\nAlioli, 1 tomate, melón y miga de pan. Preparar el alioli; añadir el tomate, el melón y la miga de pan y batirlo todo.\n\nMANOLO · OTRA VERSIÓN\n1 melón; ¼ de nata líquida o leche evaporada; ½ pastilla de caldo de pollo; un poco de sal. La nota no recoge la preparación."
  add(P("text","Tres ajos blancos con melón","PREPARACIONES INCOMPLETAS EN LAS NOTAS",ajo))
  let carpaccio = "AUTOR: INSTAGRAM\n\nINGREDIENTES\n2 tomates azules\n⅔ de limón\n5 tomates cherry\nAceite de oliva virgen extra\n2 cebollas chalotas o 1 morada\n8 cucharadas de vinagre de Jerez\n100 ml de agua\n5 cubitos de hielo\nLascas de parmesano\nPimienta negra\nNueces y cebollino\n\nPREPARACIÓN\nLa preparación continúa fuera de la zona visible y debe cotejarse con las siguientes fotografías."
  add(P("text","Carpaccio de tomate","RECETA NO CLARA — FALTA LA PREPARACIÓN",carpaccio))
 }
 for (i,r) in entries.enumerated(){
  let lines=r.text.components(separatedBy:"\n");let size=28
  let chunks=stride(from:0,to:max(lines.count,1),by:size).map{Array(lines[$0..<min($0+size,lines.count)]).joined(separator:"\n")}
  for (j,chunk) in chunks.enumerated(){let heading="Foto \(i+1) · \(group)";let label="RECETA NO CLARA — REVISAR Y CONFIRMAR";let contents="ARCHIVO: \(r.source)\n\n"+chunk+(chunks.count>1 ? "\n\nLECTURA \(j+1) DE \(chunks.count)" : "");add(P("text",heading,label,contents))}
  add(P("photo",r.source,"","",root.appendingPathComponent("fotos de recetas a transcribir").appendingPathComponent(r.source)))
 }
 print("Procesada sección \(group): \(entries.count) fotos");fflush(stdout)
}
let out=root.appendingPathComponent("recetario-familiar-cotejadas.pdf")
guard doc.write(to:out) else {fatalError("No se pudo escribir el PDF")};print("PDF terminado: \(doc.pageCount) páginas")
