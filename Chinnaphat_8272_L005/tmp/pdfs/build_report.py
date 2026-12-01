from pathlib import Path
from html.parser import HTMLParser
from docx import Document
from docx.shared import Pt, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from copy import deepcopy
import re
from PIL import Image, ImageFilter

BASE=Path('tmp/pdfs/source-final-report.docx')
HTML=Path('output/pdf/CourtBook_FinalReport_67178272.html')
OUT=Path('output/docx/67178272_ชินภัทร_ทรัพย์สมบัติ_CourtBook_FinalReport_เทียบPDF.docx')
class Node:
 def __init__(self,tag,attrs=()): self.tag=tag; self.attrs=dict(attrs); self.children=[]
class TreeParser(HTMLParser):
 def __init__(self): super().__init__(convert_charrefs=True); self.root=Node('root'); self.stack=[self.root]
 def handle_starttag(self,tag,attrs):
  n=Node(tag,attrs); self.stack[-1].children.append(n)
  if tag not in {'br','img','hr','meta','link','input'}: self.stack.append(n)
 def handle_startendtag(self,tag,attrs): self.stack[-1].children.append(Node(tag,attrs))
 def handle_endtag(self,tag):
  for i in range(len(self.stack)-1,0,-1):
   if self.stack[i].tag==tag: self.stack=self.stack[:i]; break
 def handle_data(self,data): self.stack[-1].children.append(data)
def txt(n): return n if isinstance(n,str) else ''.join(txt(c) for c in n.children)
def find_all(n,tag=None):
 if isinstance(n,str): return
 if tag is None or n.tag==tag: yield n
 for c in n.children: yield from find_all(c,tag)
def font_run(run,size=None,bold=None,name='Angsana New',italic=None):
 run.font.name=name
 rpr=run._element.get_or_add_rPr()
 rfonts=rpr.rFonts
 if rfonts is None: rfonts=OxmlElement('w:rFonts');rpr.insert(0,rfonts)
 for k in ('ascii','hAnsi','eastAsia','cs'): rfonts.set(qn('w:'+k),name)
 if size is not None: run.font.size=Pt(size)
 if bold is not None: run.bold=bold
 if italic is not None: run.italic=italic
 run.font.color.rgb=__import__('docx').shared.RGBColor(0,0,0)
def add_inline(p,n,bold=False,italic=False,size=None):
 if isinstance(n,str):
  if n: font_run(p.add_run(n),size=size,bold=bold,italic=italic)
  return
 if n.tag=='br':
  p.add_run().add_break(); return
 b=bold or n.tag in ('b','strong')
 it=italic or n.tag in ('i','em')
 for c in n.children: add_inline(p,c,b,it,size)
def clean(s): return re.sub(r'\s+',' ',s).strip()
def no_cell_margins(table):
 tblPr=table._tbl.tblPr
 borders=tblPr.find(qn('w:tblBorders'))
 if borders is None: borders=OxmlElement('w:tblBorders'); tblPr.append(borders)
 for edge in ('top','left','bottom','right','insideH','insideV'):
  el=OxmlElement('w:'+edge); el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'6'); el.set(qn('w:color'),'333333'); borders.append(el)
 for row in table.rows:
  for cell in row.cells:
   cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   tcPr=cell._tc.get_or_add_tcPr(); mar=OxmlElement('w:tcMar')
   for side,val in [('top','65'),('start','75'),('bottom','65'),('end','75')]:
    x=OxmlElement('w:'+side);x.set(qn('w:w'),val);x.set(qn('w:type'),'dxa');mar.append(x)
   tcPr.append(mar)
def mark_repeat(row):
 trPr=row._tr.get_or_add_trPr(); e=OxmlElement('w:tblHeader');e.set(qn('w:val'),'true');trPr.append(e)
def add_page_num(footer):
 p=footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
 r=p.add_run();font_run(r,size=12)
 b=OxmlElement('w:fldChar'); b.set(qn('w:fldCharType'),'begin')
 ins=OxmlElement('w:instrText');ins.set(qn('xml:space'),'preserve');ins.text=' PAGE '
 sep=OxmlElement('w:fldChar');sep.set(qn('w:fldCharType'),'separate')
 t=OxmlElement('w:t');t.text='1'
 end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end')
 r._r.append(b);r._r.append(ins);r._r.append(sep);r._r.append(t);r._r.append(end)
def get_page_sections(root): return [n for n in find_all(root,'section') if 'page' in n.attrs.get('class','').split()]
def page_nodes(sec):
 cover='cover' in sec.attrs.get('class','').split()
 return cover,[c for c in sec.children if not isinstance(c,str) and c.tag not in ('style',)]

parser=TreeParser();parser.feed(HTML.read_text(encoding='utf-8'));root=parser.root
pages=get_page_sections(root)
doc=Document(str(BASE))
origsec=doc.sections[0]
page=(origsec.page_width,origsec.page_height)
# Clear the prior report body and keep the document package, styles, and final section properties.
body=doc._element.body; sectpr=body.sectPr
for child in list(body):
 if child is not sectpr: body.remove(child)
sec=doc.sections[0]
sec.page_width=page[0];sec.page_height=page[1]
sec.top_margin=Mm(22);sec.bottom_margin=Mm(19);sec.left_margin=Mm(24);sec.right_margin=Mm(24)
sec.header_distance=Mm(10);sec.footer_distance=Mm(9)
# clear inherited section furniture; the reference report has no visible page number
for p in sec.header.paragraphs: p.text=''
for p in sec.footer.paragraphs: p.text=''
# Normalize report styles to the grayscale report system used in the companion PDF.
for stylename,size,bold in [('Normal',16,False),('Heading 1',21,True),('Heading 2',18,True),('Heading 3',17,True)]:
 st=doc.styles[stylename];st.font.name='Angsana New';st.font.size=Pt(size);st.font.bold=bold;st.font.color.rgb=__import__('docx').shared.RGBColor(0,0,0)
 st._element.rPr.rFonts.set(qn('w:ascii'),'Angsana New');st._element.rPr.rFonts.set(qn('w:hAnsi'),'Angsana New');st._element.rPr.rFonts.set(qn('w:eastAsia'),'Angsana New');st._element.rPr.rFonts.set(qn('w:cs'),'Angsana New')
 st.paragraph_format.space_after=Pt(7 if stylename=='Normal' else 6);st.paragraph_format.keep_with_next=stylename!='Normal'
normal=doc.styles['Normal'];normal.paragraph_format.line_spacing=1.35;normal.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY

def add_text_paragraph(node,style='Normal',indent=True):
 p=doc.add_paragraph(style=style)
 if style=='Normal' and indent: p.paragraph_format.first_line_indent=Mm(10)
 for child in node.children: add_inline(p,child)
 return p
def add_table(node):
 rows=[r for r in find_all(node,'tr')]
 if not rows:return
 rowcells=[]
 for r in rows:
  cells=[c for c in r.children if not isinstance(c,str) and c.tag in ('td','th')]
  if cells: rowcells.append(cells)
 if not rowcells:return
 ncols=max(len(r) for r in rowcells)
 t=doc.add_table(rows=len(rowcells),cols=ncols);t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=True
 no_cell_margins(t)
 for ri,cells in enumerate(rowcells):
  for ci,src in enumerate(cells):
   cell=t.cell(ri,ci);cell.text=''
   p=cell.paragraphs[0];p.paragraph_format.space_after=Pt(1);p.paragraph_format.line_spacing=1.05
   for ch in src.children:add_inline(p,ch,bold=(ri==0 or src.tag=='th'),size=14.5)
   if ri==0 or src.tag=='th':
    for run in p.runs: run.bold=True
    shd=OxmlElement('w:shd');shd.set(qn('w:fill'),'D9EAF3');cell._tc.get_or_add_tcPr().append(shd)
 if rowcells and any(c.tag=='th' for c in rowcells[0]): mark_repeat(t.rows[0])
 doc.add_paragraph().paragraph_format.space_after=Pt(0)
def add_list(node,ordered=True):
 items=[c for c in node.children if not isinstance(c,str) and c.tag=='li']
 for idx,item in enumerate(items,1):
  p=doc.add_paragraph();p.paragraph_format.left_indent=Mm(8);p.paragraph_format.first_line_indent=Mm(-6);p.paragraph_format.space_after=Pt(3)
  marker=f'{idx}. ' if ordered else '– '
  font_run(p.add_run(marker),size=16)
  for c in item.children:add_inline(p,c)
def add_flow(node):
 items=[]
 for c in node.children:
  if isinstance(c,str): continue
  val=clean(txt(c))
  if not val:continue
  if c.tag=='b' or val in ('→','←','↔','↓'): items.append(('arrow',val))
  else: items.append(('box',val))
 if not items:return
 # Use a vertical, editable flowchart like the reference document.
 cells=[]
 for kind,val in items:
  if kind=='box': cells.append(('box',val))
  else:
   if cells and cells[-1][0]=='box': cells.append(('arrow','↓'))
 if cells and cells[-1][0]=='arrow':cells.pop()
 t=doc.add_table(rows=len(cells),cols=1);t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=True
 for i,(kind,val) in enumerate(cells):
  cell=t.cell(i,0);cell.text='';p=cell.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(0)
  font_run(p.add_run(val),size=15 if kind=='arrow' else 14,bold=(kind=='box'))
  if kind=='arrow':
   borders=OxmlElement('w:tcBorders')
   for e in ('top','bottom','left','right'):
    x=OxmlElement('w:'+e);x.set(qn('w:val'),'nil');borders.append(x)
   cell._tc.get_or_add_tcPr().append(borders)
  else:
   borders=OxmlElement('w:tcBorders')
   for e in ('top','bottom','left','right'):
    x=OxmlElement('w:'+e);x.set(qn('w:val'),'single');x.set(qn('w:sz'),'6');x.set(qn('w:color'),'333333');borders.append(x)
   cell._tc.get_or_add_tcPr().append(borders)
   shd=OxmlElement('w:shd');shd.set(qn('w:fill'),'EAF3F8');cell._tc.get_or_add_tcPr().append(shd)
 doc.add_paragraph().paragraph_format.space_after=Pt(0)
def add_dfd(node):
 leaves=[]
 for c in node.children:
  if not isinstance(c,str):
   val=clean(txt(c))
   if val: leaves.append((c.attrs.get('class',''),val))
 if not leaves:return
 t=doc.add_table(rows=len(leaves),cols=2);t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=True
 for i,(kind,val) in enumerate(leaves):
  a=t.cell(i,0);b=t.cell(i,1);a.text='';b.text=''
  p=a.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;font_run(p.add_run(kind.upper()),size=12,bold=True)
  p=b.paragraphs[0];font_run(p.add_run(val),size=14)
 no_cell_margins(t)
 doc.add_paragraph().paragraph_format.space_after=Pt(0)
def process_container(node):
 cls=node.attrs.get('class','').split()
 if 'flow' in cls: add_flow(node);return
 if 'dfd' in cls or 'dfd-grid' in cls: add_dfd(node);return
 if node.tag in ('h1','h2','h3'):
  style={'h1':'Heading 1','h2':'Heading 2','h3':'Heading 3'}[node.tag]
  p=add_text_paragraph(node,style,False);p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.space_before=Pt(3);p.paragraph_format.keep_with_next=True
  return
 if node.tag=='p': add_text_paragraph(node,'Normal',True);return
 if node.tag=='ol': add_list(node,True);return
 if node.tag=='ul': add_list(node,False);return
 if node.tag=='table': add_table(node);return
 for c in node.children:
  if isinstance(c,str): continue
  if c.tag=='h1':
   p=add_text_paragraph(c,'Heading 1',False);p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.space_before=Pt(3);p.paragraph_format.keep_with_next=True
  elif c.tag=='h2':
   p=add_text_paragraph(c,'Heading 2',False);p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.keep_with_next=True
  elif c.tag=='h3':
   p=add_text_paragraph(c,'Heading 3',False);p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.keep_with_next=True
  elif c.tag=='p': add_text_paragraph(c,'Normal',True)
  elif c.tag=='ol': add_list(c,True)
  elif c.tag=='ul': add_list(c,False)
  elif c.tag=='table': add_table(c)
  elif c.tag=='div': process_container(c)

for pi,page_node in enumerate(pages):
 if pi: doc.add_page_break()
 iscover,children=page_nodes(page_node)
 if iscover:
  logo=Path('tmp/pdfs/source-media/image1.jpg')
  if logo.exists():
   lp=doc.add_paragraph();lp.alignment=WD_ALIGN_PARAGRAPH.CENTER;lp.paragraph_format.space_after=Mm(12)
   lp.add_run().add_picture(str(logo),width=Mm(32))
  for child in children:
   c=' '.join(child.attrs.get('class','').split())
   p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.space_after=Pt(3)
   if c=='uni': p.paragraph_format.space_after=Mm(25);size=18;bold=True
   elif c=='cover-title': p.paragraph_format.space_after=Mm(8);size=21;bold=True
   elif c=='cover-topic': p.paragraph_format.space_after=Mm(8);size=20;bold=False
   elif c=='cover-en': p.paragraph_format.space_after=Mm(17);size=17;bold=False
   elif c=='cover-author': p.paragraph_format.space_after=Mm(21);size=18;bold=False
   else: p.paragraph_format.space_after=Pt(0);size=16;bold=False
   for x in child.children:add_inline(p,x,bold=bold,size=size)
 else:
  for child in children: process_container(child)

# Append implementation excerpts and genuine CourtBook screens, following the
# reference report's code and output examples while keeping its source project intact.
def add_code_page(title, file_path, start, end, explanation):
 doc.add_page_break()
 p=doc.add_paragraph(style='Heading 1');p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.keep_with_next=True
 font_run(p.add_run(title),size=21,bold=True)
 p=doc.add_paragraph();p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.space_after=Pt(7)
 font_run(p.add_run(f'ไฟล์ {file_path} · บรรทัด {start}–{end}'),size=14,italic=True)
 p=doc.add_paragraph();p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.space_after=Pt(8)
 font_run(p.add_run(explanation),size=15)
 lines=Path(file_path).read_text(encoding='utf-8-sig').splitlines()[start-1:end]
 t=doc.add_table(rows=1,cols=1);t.autofit=False;t.columns[0].width=Mm(160);t.alignment=WD_TABLE_ALIGNMENT.CENTER
 cell=t.cell(0,0);cell.text='';tcPr=cell._tc.get_or_add_tcPr();shd=OxmlElement('w:shd');shd.set(qn('w:fill'),'F2F4F5');tcPr.append(shd)
 borders=OxmlElement('w:tcBorders')
 for edge in ('top','left','bottom','right'):
  el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'5');el.set(qn('w:color'),'9AA8B2');borders.append(el)
 tcPr.append(borders)
 for i,line in enumerate(lines):
  p=cell.paragraphs[0] if i==0 else cell.add_paragraph()
  p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.left_indent=Mm(1);p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=1.0
  parts=re.split(r'(//.*|"(?:\\.|[^"\\])*"|\b(?:public|private|protected|async|await|return|if|else|var|string|bool|new|true|false|null|decimal|int|uint|DateTime|Task|IActionResult)\b|\b\d+(?:\.\d+)?\b)',line)
  for part in parts:
   if not part: continue
   r=p.add_run(part);r.font.name='Consolas';r.font.size=Pt(7.6);r.font.color.rgb=__import__('docx').shared.RGBColor(25,45,55)
   if part.startswith('//'): r.font.color.rgb=__import__('docx').shared.RGBColor(0,128,64)
   elif part.startswith('"'): r.font.color.rgb=__import__('docx').shared.RGBColor(160,45,45)
   elif re.fullmatch(r'(public|private|protected|async|await|return|if|else|var|string|bool|new|true|false|null|decimal|int|uint|DateTime|Task|IActionResult)',part): r.font.color.rgb=__import__('docx').shared.RGBColor(30,80,170)
   elif re.fullmatch(r'\d+(?:\.\d+)?',part): r.font.color.rgb=__import__('docx').shared.RGBColor(125,60,150)
   r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Consolas')

def add_screen_page(title, image_path, caption, redact_boxes=()):
 doc.add_page_break()
 p=doc.add_paragraph(style='Heading 1');p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.keep_with_next=True
 font_run(p.add_run(title),size=21,bold=True)
 p=doc.add_paragraph();p.paragraph_format.first_line_indent=Mm(0);p.paragraph_format.space_after=Pt(10)
 font_run(p.add_run(caption),size=15)
 src=Path(image_path);outdir=Path('tmp/pdfs/report-images');outdir.mkdir(parents=True,exist_ok=True)
 im=Image.open(src).convert('RGB')
 for box in redact_boxes:
  crop=im.crop(box).filter(ImageFilter.GaussianBlur(radius=15));im.paste(crop,box)
 safe=outdir/(src.stem+'-report.jpg');im.save(safe,quality=92)
 p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Mm(0)
 p.add_run().add_picture(str(safe),width=Mm(160))

code_samples=[
 ('9.1 การเข้าสู่ระบบและสร้าง Session','Controllers/UserController.cs',37,86,'รับข้อมูลจากฟอร์ม ตรวจบัญชีและรหัสผ่าน ตรวจสถานะบัญชี แล้วเก็บ UserId และ RoleCode ใน Session เพื่อให้ระบบกำหนดสิทธิ์ตามบทบาท'),
 ('9.2 การขายหน้าร้านและตรวจสอบรายการ','Controllers/SalesStaffController.cs',73,121,'Controller ตรวจตะกร้าสินค้า เบอร์โทร ช่องทางชำระ และไฟล์สลิป ก่อนอ่านสินค้าและตรวจสต็อกฝั่งฐานข้อมูล'),
 ('9.3 การส่งมอบสินค้าและรับคืนอุปกรณ์','Controllers/SalesStaffController.cs',541,600,'สินค้าที่ชำระแล้วเปลี่ยนเป็น HANDED_OVER ส่วนอุปกรณ์เช่าที่รับคืนจะเปลี่ยนเป็น RETURNED คืนสต็อก และสร้างคำขอคืนมัดจำให้บัญชีตรวจ'),
 ('9.4 การอนุมัติคำขอคืนเงินสินค้า','Controllers/AccountingController.cs',507,580,'บัญชีตรวจคำขอที่ฝ่ายขายรับคืนแล้ว ตรวจยอดชำระคงเหลือและรายการคืนซ้ำ จากนั้นบันทึกช่องทาง เลขอ้างอิง และผลการคืนเงินจริง'),
 ('9.5 การแก้ไขโปรโมชั่น','Controllers/AdminController.cs',608,670,'Admin ตรวจค่าที่กรอก ช่วงเวลา และกฎของโปรโมชั่น ก่อนอัปเดตข้อมูลโปรโมชั่นในฐานข้อมูล'),
]
for sample in code_samples:add_code_page(*sample)

temp=Path(r'C:\Users\ppsadzy\AppData\Local\Temp')
def snap(prefix):
 return next(p for p in temp.glob('codex-clipboard-*.png') if p.name.startswith('codex-clipboard-'+prefix))
add_screen_page('10.1 หน้าขายสินค้าแบบ POS',snap('b9df3d62'),'ภาพหน้าจอแสดงแค็ตตาล็อกสินค้า ตัวกรองหมวดหมู่ และแผงบิลสำหรับเลือกสินค้าและชำระเงิน',[(150,345,295,460)])
add_screen_page('10.2 หน้าส่งมอบสินค้าและจัดการอุปกรณ์เช่า',snap('fe469f8d'),'ฝ่ายขายเลือกการขายที่ชำระแล้วเพื่อบันทึกส่งมอบ ส่วนรายการเช่าใช้สำหรับส่งมอบและรับคืน',[(35,220,430,440)])
add_screen_page('10.3 หน้าตรวจรับสินค้าคืน',snap('5339b501'),'ฝ่ายขายตรวจรายการคืนจากลูกค้า บันทึกสภาพสินค้า และส่งผลตรวจต่อให้บัญชี',[(25,230,420,325),(565,600,710,640)])
add_screen_page('10.4 หน้าบัญชีจัดการคำขอคืนเงิน',snap('5a53f186'),'บัญชีตรวจยอดคืนและผลตรวจจากฝ่ายขาย ก่อนบันทึกช่องทาง เลขอ้างอิง และสถานะคืนเงินจริง')
add_screen_page('10.5 ประวัติการคืนมัดจำอุปกรณ์',snap('c205ecf6'),'แสดงรายการมัดจำที่ฝ่ายขายรับคืนอุปกรณ์แล้ว บัญชีตรวจและบันทึกการคืนพร้อมข้อมูลอ้างอิง',[(1400,400,1780,700)])

# Remove unreferenced images inherited from the example DOCX (which describes a
# different project); only retain the logo and screenshots actually used here.
used={el.get(qn('r:embed')) for el in doc._element.body.iter() if el.get(qn('r:embed'))}
for rid,rel in list(doc.part.rels.items()):
 if rel.reltype.endswith('/image') and rid not in used:
  del doc.part.rels[rid]
# Metadata updated to this project; source file remains untouched.
doc.core_properties.title='รายงานฉบับสมบูรณ์ ระบบจองคิวสนามแบดมินตัน CourtBook'
doc.core_properties.subject='CSI402 ระบบจองคิวสนามแบดมินตันออนไลน์ พร้อมบริการซื้อและเช่าอุปกรณ์'
doc.core_properties.author='67178272 ชินภัทร ทรัพย์สมบัติ'
doc.core_properties.keywords='CourtBook, Badminton Court Booking, CSI402'
OUT.parent.mkdir(parents=True,exist_ok=True)
doc.save(str(OUT))
print('saved',OUT.resolve(),'size',OUT.stat().st_size,'source pages',len(pages),'paras',len(doc.paragraphs),'tables',len(doc.tables),'sections',len(doc.sections))
