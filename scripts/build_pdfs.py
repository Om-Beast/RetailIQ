"""Create the one-page recruiter overview and a readable calculated case study."""
from pathlib import Path
from xml.sax.saxutils import escape
import json
import re
import shutil
import csv
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor,white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,KeepTogether
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage

ROOT=Path(__file__).resolve().parents[1]


def register_fonts():
    base=Path('/usr/share/fonts/truetype/dejavu')
    if (base/'DejaVuSans.ttf').exists():
        pdfmetrics.registerFont(TTFont('Retail',str(base/'DejaVuSans.ttf')))
        pdfmetrics.registerFont(TTFont('RetailBold',str(base/'DejaVuSans-Bold.ttf')))
        return 'Retail','RetailBold'
    return 'Helvetica','Helvetica-Bold'


def para(text,size=10,color='#65758a',bold=False,width=500):
    font='RetailBold' if bold and 'RetailBold' in pdfmetrics.getRegisteredFontNames() else 'Retail' if 'Retail' in pdfmetrics.getRegisteredFontNames() else 'Helvetica-Bold' if bold else 'Helvetica'
    style=ParagraphStyle('p',fontName=font,fontSize=size,leading=size*1.55,textColor=HexColor(color),spaceAfter=0,alignment=TA_LEFT)
    return Paragraph(text,style)


def overview(path):
    reg,bold=register_fonts();s=json.loads((ROOT/'data/processed/summary.json').read_text());W,H=A4
    c=Canvas(str(path),pagesize=A4);c.setTitle('RetailIQ - Fashion Retail Intelligence');c.setAuthor('Om Kesharwani')
    c.setFillColor(HexColor('#203e61'));c.rect(0,H-8,W,8,fill=1,stroke=0)
    c.setFont(bold,29);c.drawString(40,H-64,'RetailIQ')
    c.setFillColor(HexColor('#15a386'));c.setFont(reg,10);c.drawString(40,H-84,'FASHION RETAIL INTELLIGENCE & DECISION SUPPORT')
    p=para('Turn retail data into profitable business decisions.',13,'#203e61');p.wrapOn(c,W-80,45);p.drawOn(c,40,H-116)
    p=para('Independent portfolio project by Om Kesharwani · IIITDM Jabalpur · B.Tech 2027<br/>Fictional retailer. Reproducible synthetic data. No Bene Kleed affiliation.',8.5);p.wrapOn(c,W-80,40);p.drawOn(c,40,H-153)
    c.setStrokeColor(HexColor('#e4eaf0'));c.line(40,H-170,W-40,H-170)
    cols=[('155,069','order lines'),('12,000','customer records'),('1,280','SKUs'),('24 months','Dec 2024-Nov 2026')]
    for i,(v,l) in enumerate(cols):
        x=40+i*(W-80)/4;c.setFillColor(HexColor('#203e61'));c.setFont(bold,17);c.drawString(x,H-202,v);c.setFillColor(HexColor('#738092'));c.setFont(reg,8);c.drawString(x,H-219,l)
    shot=ROOT/'screenshots/dashboard/overview-desktop.jpg';im=PILImage.open(shot);iw=min(W-80,260*im.width/im.height);ih=iw*im.height/im.width
    c.drawImage(str(shot),(W-iw)/2,H-241-ih,width=iw,height=ih)
    y=H-257-ih
    c.setFillColor(HexColor('#203e61'));c.setFont(bold,11);c.drawString(40,y,'Business questions answered')
    p=para('Which channels retain profit after returns and fees? Which original receipt layers tie up capital? Which SKU/warehouse positions need a supply review? Every action includes evidence and assumptions.',9);pw,ph=p.wrap(W-80,70);p.drawOn(c,40,y-10-ph);y-=ph+38
    c.setFont(bold,11);c.setFillColor(HexColor('#203e61'));c.drawString(40,y,'Calculated findings from the simulation')
    with (ROOT/'data/processed/inventory_analysis.csv').open() as stream:critical_count=sum(r['priority']=='Critical' for r in csv.DictReader(stream))
    finding=f"INR {s['inventory']['aged_capital_paise']/100:,.0f} of stock cost is older than 90 days ({s['inventory']['aged_capital_paise']/s['inventory']['value_paise']:.1%} of inventory value). {critical_count} SKU/warehouse positions have cover below lead time. These are cost exposure and planning signals, not realised business improvements."
    p=para(escape(finding),9);_,ph=p.wrap(W-80,70);p.drawOn(c,40,y-10-ph);y-=ph+36
    c.setFont(bold,11);c.setFillColor(HexColor('#203e61'));c.drawString(40,y,'What is delivered')
    p=para('Interactive React/TypeScript dashboard · FastAPI · 32 PostgreSQL analyses · FIFO stock ageing and MOQ replenishment · 14-sheet formula-based Excel workbook · 8 MIS reports · Power BI-ready DAX/M/model assets · chronological forecasting · 64 interview Q&amp;A.',9);_,ph=p.wrap(W-80,70);p.drawOn(c,40,y-10-ph);y-=ph+28
    p=para('Native Power BI report assembly and Excel PivotTables require Desktop setup. SQL was verified in embedded PostgreSQL. The hosted demo is static; the Python API is delivered and locally tested.',8);_,ph=p.wrap(W-80,50);p.drawOn(c,40,max(34,y-ph))
    c.save()


def markdown_pdf(source,path,title):
    register_fonts();styles=getSampleStyleSheet()
    styles['Normal'].fontName='Retail' if 'Retail' in pdfmetrics.getRegisteredFontNames() else 'Helvetica';styles['Normal'].fontSize=9;styles['Normal'].leading=14;styles['Normal'].textColor=HexColor('#53657a')
    for name in ['Heading1','Heading2','Heading3']:
        styles[name].fontName='RetailBold' if 'RetailBold' in pdfmetrics.getRegisteredFontNames() else 'Helvetica-Bold';styles[name].textColor=HexColor('#203e61')
    styles['Heading1'].fontSize=20;styles['Heading1'].leading=26;styles['Heading2'].fontSize=13;styles['Heading2'].leading=19;styles['Heading2'].spaceBefore=14
    def inline(s):
        s=escape(s);s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s);s=re.sub(r'`([^`]+)`',r'<font color="#203e61">\1</font>',s);return s
    lines=source.read_text().splitlines();story=[];i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('|'):
            table_lines=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                if not re.fullmatch(r'[| :\-]+',lines[i].strip()):table_lines.append([v.strip() for v in lines[i].strip().strip('|').split('|')])
                i+=1
            data=[[Paragraph(inline(v),styles['Normal']) for v in r] for r in table_lines]
            width=(A4[0]-80)/len(data[0]);t=Table(data,colWidths=[width]*len(data[0]),repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#edf3f8')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.6,HexColor('#c6d3e0')),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]));story.extend([t,Spacer(1,10)]);continue
        if line.startswith('# '):story.append(Paragraph(inline(line[2:]),styles['Heading1']))
        elif line.startswith('## '):story.append(Paragraph(inline(line[3:]),styles['Heading2']))
        elif line.startswith('### '):story.append(Paragraph(inline(line[4:]),styles['Heading3']))
        else:story.extend([Paragraph(inline(line),styles['Normal']),Spacer(1,7)])
        i+=1
    def footer(c,doc):
        c.saveState();c.setFont('Helvetica',8);c.setFillColor(HexColor('#8491a2'));c.drawString(40,24,'RetailIQ · Synthetic retail analysis');c.drawRightString(A4[0]-40,24,f'{doc.page}');c.restoreState()
    SimpleDocTemplate(str(path),pagesize=A4,leftMargin=40,rightMargin=40,topMargin=37,bottomMargin=40,title=title,author='Om Kesharwani').build(story,onFirstPage=footer,onLaterPages=footer)


def build():
    out=ROOT/'docs/recruiter-pack';out.mkdir(parents=True,exist_ok=True)
    overview(out/'RetailIQ_Overview.pdf')
    markdown_pdf(ROOT/'docs/business-case-study/CASE_STUDY.md',out/'RetailIQ_Business_Case_Study.pdf','RetailIQ - Business Case Study')
    shutil.copyfile(out/'RetailIQ_Overview.pdf',ROOT/'frontend/public/downloads/RetailIQ_Overview.pdf')
    shutil.copyfile(out/'RetailIQ_Business_Case_Study.pdf',ROOT/'frontend/public/downloads/RetailIQ_Business_Case_Study.pdf')


if __name__=='__main__':build()
