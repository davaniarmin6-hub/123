from pathlib import Path
from io import BytesIO
from copy import deepcopy
import re, json, zipfile, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from lxml import etree
ROOT=Path(__file__).resolve().parent
p=Presentation()
p.slide_width=Inches(1280/96)
p.slide_height=Inches(720/96)
B='822433'; INK='292528'; MUTED='696166'; PALE='F3E6E8'; WHITE='FFFFFF'; BORDER='DFD6D5'; LIGHT='F8F5F4'; TEAL='356F74'
pdfmetrics.registerFont(TTFont('local','/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('localbold','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'))
boxes=[]
def u(n): return Inches(n/96)
def col(n):return RGBColor.from_string(n)
def wrap(txt,w,size,bold=False):
 lines=[]
 for para in txt.split('\n'):
  if not para:lines.append('');continue
  cur=''
  for word in para.split():
   nxt=(cur+' '+word).strip()
   if cur and pdfmetrics.stringWidth(nxt,'localbold' if bold else 'local',size)>w:
    lines.append(cur);cur=word
   else:cur=nxt
  lines.append(cur)
 return lines

def tx(s,txt,x,y,w,size=23,bold=False,color=INK,max_h=None,align=None):
 lines=wrap(txt,w,size,bold);h=len(lines)*size*1.2+5
 if max_h is not None:assert h<=max_h,(txt,h,max_h)
 assert x>=0 and x+w<=1280 and y+h<=720,(txt,h)
 sh=s.shapes.add_textbox(u(x),u(y),u(w),u(h));tf=sh.text_frame
 tf.clear();tf.word_wrap=False;tf.auto_size=MSO_AUTO_SIZE.NONE
 tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
 for i,line in enumerate(lines):
  q=tf.paragraphs[0] if i==0 else tf.add_paragraph();q.text=line
  q.font.name='Arial';q.font.size=Pt(size*.75);q.font.bold=bold;q.font.color.rgb=col(color)
  q.space_before=q.space_after=Pt(0);q.line_spacing=Pt(size*1.2*.75)
  if align is not None:q.alignment=align
 boxes.append(dict(slide=len(p.slides),text=txt,x=x,y=y,w=w,h=h))
 return sh

def rect(s,x,y,w,h,fill=WHITE,border=False,round=True):
 sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if round else MSO_SHAPE.RECTANGLE,u(x),u(y),u(w),u(h))
 if round:sh.adjustments[0]=.035
 sh.fill.solid();sh.fill.fore_color.rgb=col(fill)
 if border:sh.line.color.rgb=col(BORDER);sh.line.width=Pt(.6)
 else:sh.line.fill.background()
 sh._element.spPr.append(OxmlElement('a:effectLst'))
 style=sh._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}style')
 if style is not None:
  ref=style.find('{http://schemas.openxmlformats.org/drawingml/2006/main}effectRef')
  if ref is not None:ref.set('idx','0')
 return sh

def line(s,x1,y1,x2,y2,c=B,width=2):
 sh=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,u(x1),u(y1),u(x2),u(y2));sh.line.color.rgb=col(c);sh.line.width=Pt(width*.75)
 sh._element.spPr.append(OxmlElement('a:effectLst'))
 return sh

def arrow(s,x1,y,x2,c=B):
 line(s,x1,y,x2,y,c);line(s,x2-8,y-5,x2,y,c);line(s,x2-8,y+5,x2,y,c)

def band(s,txt,y=599):
 rect(s,52,y,1176,53,PALE);tx(s,txt,69,y+13,1142,22,True,B,max_h=35)

def card(s,x,y,w,h,title,body,fill=WHITE,body_size=24):
 rect(s,x,y,w,h,fill,True);tx(s,title,x+20,y+19,w-40,25,True,B,max_h=69)
 tx(s,body,x+20,y+85,w-40,body_size,max_h=h-96)

def note(s,txt,sec=30):
 s.notes_slide.notes_text_frame.text=f'Suggested speaking time: {sec} seconds\n\n'+txt

def new(stage,title,source=''):
 s=p.slides.add_slide(p.slide_layouts[6])
 # Remove any layout placeholders to make body dimensions predictable.
 for sh in list(s.shapes):sh._element.getparent().remove(sh._element)
 rect(s,0,0,1280,720,WHITE,False,False);rect(s,0,0,10,720,B,False,False)
 tx(s,stage,52,28,1100,18,True,B)
 tx(s,title,52,70,1176,36,True,max_h=54)
 line(s,52,666,1228,666,BORDER,1)
 tx(s,source,52,681,1064,13,color=MUTED,max_h=23)
 return s
