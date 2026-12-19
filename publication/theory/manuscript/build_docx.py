"""Render editable text and verified reference records to manuscript and supplement DOCX."""
from pathlib import Path
import json, re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from docx.opc.constants import RELATIONSHIP_TYPE as RT
P=Path(__file__).resolve().parent; ROOT=P.parent;F=ROOT/'figures'
meta=json.loads((P/'reference_metadata.json').read_text())
ids=['10.1006/jhev.2000.0435','10.1016/j.jhevol.2023.103358','10.1098/rsos.160734','10.1098/rstb.2010.0132','10.1073/pnas.1520492112','10.1371/journal.pcbi.1005302','10.1098/rspb.2018.0712','10.1038/ncomms7029','10.1371/journal.pone.0191071','10.1098/rspb.2020.1885','10.1038/s41562-019-0567-9','10.1007/s11097-010-9174-y','10.1098/rstb.2024.0448','10.1016/j.jecp.2020.105031','10.1086/704710','10.1126/sciadv.aax5913','10.2307/4128416','10.1126/science.1170165','10.1073/pnas.1520288113','10.1038/nature06204','10.1016/j.quascirev.2019.06.012','10.1038/s41586-024-07126-4','10.1038/s41562-024-01836-5','10.1073/pnas.0900957106','10.1086/650296','10.1109/18.481781','10.1371/journal.pone.0018239','10.1017/ehs.2020.19','10.1098/rstb.2016.0428','10.1016/j.jtbi.2019.04.013','10.1016/j.tics.2016.07.002','10.1073/pnas.2530750123','10.7183/0002-7316.76.3.547','10.1126/science.1175028','10.1038/nature11660','10.1038/s41598-020-61839-w','10.1007/s10539-026-10024-w']
meta['MASSEY']={'author':[{'family':'Massey','given':'J. L.'}],'published':{'date-parts':[[1994]]},'title':['Guessing and entropy'],'container-title':['Proceedings of the 1994 IEEE International Symposium on Information Theory'],'page':'204','url':'https://www.isiweb.ee.ethz.ch/archive/massey_pub/pdf/BI633.pdf'};ids.append('MASSEY')
for d,pg in [('10.1073/pnas.1520492112','E6762–E6769'),('10.1073/pnas.1520288113','E2241–E2247')]:meta[d]['page']=pg
meta['10.1006/jhev.2000.0435']['author'][0]['family']='McBrearty';meta['10.1109/18.481781']['author'][0]['family']='Arıkan';meta['10.1086/650296']['title']=['Coevolution of composite-tool technology, constructive memory, and language'];meta['10.2307/4128416']['title']=['Demography and cultural evolution: How adaptive cultural processes can produce maladaptive losses—The Tasmanian case'];meta['10.1126/science.1170165']['title']=['Late Pleistocene demography and the appearance of modern human behavior'];meta['10.1086/704710']['title']=['Forager mobility in constructed environments'];meta['10.1371/journal.pcbi.1005302']['title']=['Game-changing innovations: How culture can change the parameters of its own evolution and induce abrupt cultural shifts'];meta['10.1006/jhev.2000.0435']['title']=["The revolution that wasn't: A new interpretation of the origin of modern human behavior"];meta['10.1126/science.1175028']['title']=['Fire as an engineering tool of early modern humans'];meta['10.1371/journal.pone.0018239']['title']=['Variable cultural acquisition costs constrain cumulative cultural evolution'];meta['10.1016/j.tics.2016.07.002']['title']=['Cognitive offloading'];meta['10.7183/0002-7316.76.3.547']['title']=['The impact of site sample size on the reconstruction of culture histories'];meta['10.1098/rstb.2024.0448']['container-title']=['Philosophical Transactions of the Royal Society B: Biological Sciences']
for d in ids:
 if 'error' in meta[d]:raise ValueError('Missing citation '+d)

def author(a):
 parts=a.get('given','').split();initials=[]
 for v in parts:
  if '-' in v:initials.append('-'.join(i[0].upper()+'.' for i in v.split('-') if i))
  elif len(v)>1 and v.replace('.','').isupper():initials.extend(c+'.' for c in v if c.isalpha())
  elif v:initials.append(v[0].upper()+'.')
 return a['family']+', '+' '.join(initials)
def year(j):return j.get('published-print',j['published'])['date-parts'][0][0]
def srt(d):
 j=meta[d];return tuple(a['family'].lower().replace("'",'') for a in j['author']),year(j)
def hyperlink(p,url):
 i=p.part.relate_to(url,RT.HYPERLINK,is_external=True);link=OxmlElement('w:hyperlink');link.set(qn('r:id'),i);run=OxmlElement('w:r');rp=OxmlElement('w:rPr');cl=OxmlElement('w:color');cl.set(qn('w:val'),'000000');rp.append(cl);run.append(rp);t=OxmlElement('w:t');t.text=url;run.append(t);link.append(run);p._p.append(link)

def math_node(name, *kids):
 e=OxmlElement('m:'+name)
 for k in kids:e.append(k)
 return e

def mr(text):
 t=math_node('t');t.text=text;return math_node('r',t)

def arg(n, *kids):return math_node(n,*kids)

def sub(base,below):return math_node('sSub',arg('e',mr(base)),arg('sub',mr(below)))
def sup(base,above):return math_node('sSup',arg('e',mr(base)),arg('sup',mr(above)))
def subsup(base,below,above):return math_node('sSubSup',arg('e',mr(base)),arg('sub',mr(below)),arg('sup',mr(above)))
def frac(top,bottom):return math_node('f',arg('num',mr(top)),arg('den',mr(bottom)))
def summ(lo,hi,*content):
 char=math_node('chr');char.set(qn('m:val'),'∑');lim=math_node('limLoc');lim.set(qn('m:val'),'undOvr');return math_node('nary',math_node('naryPr',char,lim),arg('sub',mr(lo)),arg('sup',mr(hi)),arg('e',*content))
def equation(n):
 if n==1:return math_node('oMath',sub('P','acq'),mr('='),summ('t=1','h',sup('q','t−1'),mr('[F(Amt)−F(Am(t−1))]')))
 if n==2:return math_node('oMath',sup('b','*'),mr('='),sub('min','π'),sub('max','j∈π'),mr('h(j,'),sub('M','j'),mr(')'))
 if n==3:return math_node('oMath',subsup('p','arr','*'),mr('='),frac('Qc','1−QB'))
 if n==4:return math_node('oMath',subsup('p','occ','*'),mr('='),frac('1','d'),summ('t=0','d−1',mr('['),mr('α'),summ('i=0','t−1',sup('β','i')),mr('+'),sup('β','t'),subsup('p','arr','*'),mr(']')))
 raise ValueError(n)

def build(source,out,supp=False):
 doc=Document();sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11);sec.top_margin=sec.bottom_margin=Inches(.85);sec.left_margin=sec.right_margin=Inches(.9);sec.header_distance=Inches(.4)
 styles=doc.styles
 for name in ['Normal','Title','Subtitle','Heading 1','Heading 2']:
  s=styles[name];s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0);s.font.bold=False;s.font.italic=False
  if name!='Normal':
   rpr=s.element.find(qn('w:rPr'));rfonts=rpr.find(qn('w:rFonts')) if rpr is not None else None
   if rfonts is not None:
    for k in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
     if qn('w:'+k) in rfonts.attrib:del rfonts.attrib[qn('w:'+k)]
 normal=styles['Normal'];normal.font.size=Pt(11.5);pf=normal.paragraph_format;pf.line_spacing=1.15;pf.space_after=Pt(6);pf.widow_control=True;pf.first_line_indent=Inches(.28)
 for n,size in [('Heading 1',15),('Heading 2',12.5)]:
  s=styles[n];s.font.size=Pt(size);s.font.bold=True;f=s.paragraph_format;f.space_before=Pt(11);f.space_after=Pt(5);f.keep_with_next=True;f.keep_together=True;f.first_line_indent=0
 for n,size,after in [('Title',23,8),('Subtitle',14,14)]:
  s=styles[n];s.font.size=Pt(size);s.font.bold=n=='Title';f=s.paragraph_format;f.space_after=Pt(after);f.keep_with_next=True;f.first_line_indent=0;f.alignment=WD_ALIGN_PARAGRAPH.CENTER
  for b in s.element.xpath('./w:pPr/w:pBdr'):b.getparent().remove(b)
 def style(name,size,bold=False,italic=False,after=3,before=0,keep=False):
  s=styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH);s.base_style=normal;s.font.name='Times New Roman';s.font.size=Pt(size);s.font.bold=bold;s.font.italic=italic;s.font.color.rgb=RGBColor(0,0,0);f=s.paragraph_format;f.first_line_indent=0;f.line_spacing=1.08;f.space_before=Pt(before);f.space_after=Pt(after);f.keep_with_next=keep;f.widow_control=True;return s
 style('Byline',12,after=2,keep=True);style('Figure Number',11.5,bold=True,after=2,before=6,keep=True);style('Figure Title',11.5,italic=True,after=5,keep=True);style('Figure Image',11.5,after=3,keep=True);style('Figure Note',10.5,after=8);style('Abstract Text',11.5,after=8);style('Keywords',11,after=8);style('Equation',12.5,after=8,before=6);refstyle=style('APA Reference',11.5,after=6);refstyle.paragraph_format.left_indent=Inches(.44);refstyle.paragraph_format.first_line_indent=Inches(-.44);refstyle.paragraph_format.keep_together=True;refstyle.paragraph_format.line_spacing=1.12
 h=sec.header.paragraphs[0];h.alignment=WD_ALIGN_PARAGRAPH.RIGHT;h.paragraph_format.first_line_indent=0;h.paragraph_format.space_after=0;r=h.add_run();r.font.name='Times New Roman';r.font.size=Pt(10);f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');r._r.addnext(f)
 abstract=False; fn=0; en=0
 from PIL import Image
 for ln in source.read_text().splitlines():
  if not ln:continue
  if ln.startswith('TITLE '):doc.add_paragraph(ln[6:],style='Title')
  elif ln.startswith('SUBTITLE '):doc.add_paragraph(ln[9:],style='Subtitle')
  elif ln.startswith('AUTHOR ') or ln.startswith('DATE '):
   p=doc.add_paragraph(ln.split(' ',1)[1],style='Byline');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
  elif ln.startswith('H1 '):
   label=ln[3:];abstract=label=='Abstract';p=doc.add_heading(label,1)
   if label=='References':p.paragraph_format.page_break_before=True
  elif ln.startswith('H2 '):doc.add_heading(ln[3:],2)
  elif ln.startswith('KEYWORDS '):
   p=doc.add_paragraph(style='Keywords');p.add_run('Keywords: ').italic=True;p.add_run(ln[9:]);abstract=False
  elif ln.startswith('EQ '):
   en+=1;p=doc.add_paragraph(style='Equation');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p._p.append(equation(en));p.add_run('     ('+str(en)+')');p.paragraph_format.keep_together=True
  elif ln.startswith('FIG '):
   fp,title,note=ln[4:].split('|',2);fn+=1;num=('S' if supp else '')+str(fn);doc.add_paragraph('Figure '+num,style='Figure Number');doc.add_paragraph(title,style='Figure Title')
   im=(F/f'{fp}.png').resolve();w,hh=Image.open(im).size;maxwidth=min(6.65,4.9*w/hh)
   p=doc.add_paragraph(style='Figure Image');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;shape=p.add_run().add_picture(str(im),width=Inches(maxwidth));shape._inline.docPr.set('descr',title+'. '+note)
   p=doc.add_paragraph(style='Figure Note');p.paragraph_format.keep_together=True;p.add_run('Note. ').italic=True;p.add_run(note)
  else:doc.add_paragraph(ln,style='Abstract Text' if abstract else 'Normal')
 if not supp:
  for d in sorted(ids,key=srt):
   j=meta[d];ns=[author(a) for a in j['author']];a=ns[0] if len(ns)==1 else ', '.join(ns[:-1])+', & '+ns[-1];t=j['title'][0];t=t[0].upper()+t[1:];p=doc.add_paragraph(style='APA Reference');p.add_run(f'{a} ({year(j)}). {t.rstrip(".")}. ' if not t.endswith('?') else f'{a} ({year(j)}). {t} ')
   journal=j['container-title'][0];vol=j.get('volume');p.add_run(journal+(', '+vol if vol else '')).italic=True
   if j.get('issue'):p.add_run('('+j['issue']+')')
   page=j.get('page') or j.get('article-number')
   if page:
    pg=str(page).replace('-','–');art=j.get('article-number') is not None or re.fullmatch(r'[a-z]+\d+',pg) or re.fullmatch(r'\d{5,}',pg);p.add_run(', '+('Article ' if art else '')+pg)
   p.add_run('. ');hyperlink(p,j.get('url','https://doi.org/'+d))
 props=doc.core_properties;props.title='The Ecology of Cumulative Technological Knowledge' if not supp else 'Supplementary Methods and Results';props.author='Trey Menefee';props.subject='Finite acquisition, technological dependencies, material renewal and cultural persistence'
 doc.save(out);print(out,len(doc.paragraphs),'paragraphs;',fn,'figures;',en,'equations')
build(P/'manuscript.txt',P/'The Ecology of Cumulative Technological Knowledge.docx')
build(P/'supplement.txt',P/'Supplementary Methods and Results.docx',True)
