"""Build editable, placeholder-only cover and reviewer-response examples."""
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ASSETS = Path(__file__).resolve().parent.parent / 'assets'
BLUE = '006F96'
PALE = 'E1F1F6'

def setup(d):
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.5)
    s.top_margin, s.bottom_margin = Cm(2.35), Cm(2.1)
    style = d.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(11)
    style.paragraph_format.space_after = Pt(8)
    style.paragraph_format.line_spacing = 1.22
    p = s.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f = OxmlElement('w:fldSimple'); f.set(qn('w:instr'), 'PAGE'); p._p.append(f)

def para(d, text='', bold=False, size=None, color=None, align=None, after=8):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(after)
    if align is not None: p.alignment = align
    r = p.add_run(text); r.bold = bold
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor.from_string(color)
    return p

def line(p, color=BLUE):
    pPr = p._p.get_or_add_pPr(); b = OxmlElement('w:pBdr'); v = OxmlElement('w:bottom')
    for k, val in [('val','single'),('sz','9'),('space','8'),('color',color)]: v.set(qn('w:'+k), val)
    b.append(v); pPr.append(b)

def cell_style(cell, fill, border=BLUE):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); tcPr.append(shd)
    borders = OxmlElement('w:tcBorders')
    for side in ('top','left','bottom','right'):
        el=OxmlElement('w:'+side)
        for k,v in [('val','single'),('sz','9'),('color',border)]: el.set(qn('w:'+k),v)
        borders.append(el)
    tcPr.append(borders)
    mar=OxmlElement('w:tcMar')
    for side in ('top','bottom','left','right'):
        el=OxmlElement('w:'+side); el.set(qn('w:w'),'105'); el.set(qn('w:type'),'dxa'); mar.append(el)
    tcPr.append(mar)

def box(d, label, text, header=False, gray=False):
    t=d.add_table(rows=2 if header else 1, cols=1); t.autofit=False
    t.columns[0].width=Cm(16)
    if header:
        cell=t.cell(0,0); cell_style(cell,BLUE); p=cell.paragraphs[0]
        p.paragraph_format.space_after=Pt(0); r=p.add_run(label); r.bold=True; r.font.color.rgb=RGBColor(255,255,255)
        cell=t.cell(1,0); cell_style(cell,PALE)
        p=cell.paragraphs[0]; p.paragraph_format.space_after=Pt(0); p.add_run(text)
    else:
        cell=t.cell(0,0); cell_style(cell,'F7F7F7' if gray else PALE,'CCCCCC' if gray else BLUE)
        p=cell.paragraphs[0]; p.paragraph_format.space_after=Pt(0)
        p.add_run(label+' ').bold=True; p.add_run(text)
    para(d,after=2)

def cover():
    d=Document(); setup(d)
    para(d,'Cover Letter',True,18,BLUE,after=7)
    for title,value in [('Manuscript','[Manuscript title]'),('Authors','[Author names]'),('Corresponding Author','[Name]'),('Submitted to','[Journal]     [Date]')]:
        p=para(d,after=2); p.add_run(title+': ').bold=True; p.add_run(value)
    line(para(d,after=20))
    para(d,'Dear Editor,')
    para(d,'Please consider our manuscript, “[Manuscript title],” for publication in [Journal].')
    para(d,'[Briefly describe the research problem, approach, evidence and principal findings. Explain the relevance to the journal’s readership.]')
    para(d,'The main contributions are:')
    for item in ['[Contribution supported by the manuscript]','[Contribution supported by the manuscript]','[Contribution supported by the manuscript]']:
        p=d.add_paragraph(item,style='List Bullet'); p.paragraph_format.space_after=Pt(1)
    para(d,'[Include only statements required by the journal and confirmed by the authors.]')
    para(d,'Thank you for considering our manuscript.')
    para(d,'Sincerely,\n[Corresponding author]\n[Affiliation]\n[Email]',after=15)
    line(para(d,after=13),'D5D5D5')
    para(d,'Declarations',True)
    para(d,'[Insert applicable declarations after confirmation, or remove this section if not required.]')
    d.save(ASSETS/'cover-letter-template.docx')

def heading(d,text): para(d,text,True,16,after=16)
def response():
    d=Document(); setup(d)
    para(d,after=45)
    para(d,'Responses to Reviewers’ Comments\nManuscript [ID]',size=15,align=WD_ALIGN_PARAGRAPH.CENTER,after=30)
    para(d,'[Manuscript title]',True,20,align=WD_ALIGN_PARAGRAPH.CENTER,after=32)
    para(d,'Responses prepared for',size=14,align=WD_ALIGN_PARAGRAPH.CENTER,after=12)
    para(d,'[Journal name]',size=16,align=WD_ALIGN_PARAGRAPH.CENTER,after=14)
    para(d,'by\n\n[Authors, if permitted by the review policy]',size=12,align=WD_ALIGN_PARAGRAPH.CENTER)
    d.add_page_break()
    para(d,'Dear Editor,')
    para(d,'Please find our response to the decision on manuscript [ID], “[Manuscript title].” We appreciate the editor’s and reviewers’ feedback. The following pages provide a summary and a point-by-point response.')
    para(d,'Sincerely,\n\n[Author name, if permitted]')
    para(d,after=120)
    para(d,'Note: Editor and reviewer comments are presented in labeled boxes. Responses appear below them; excerpts of revised text are shown in gray. Verify all references and manuscript locations against the submitted version.')
    d.add_page_break()
    heading(d,'Authors’ Response to the Editor')
    box(d,'General Comments.','[Paste the editor’s comment, or clearly label a faithful summary.]')
    para(d,'Response: [Provide a specific, evidence-based response and a concise summary of changes.]')
    para(d,'1. [Verified modification and location.]\n2. [Verified modification and location.]')
    box(d,'Concluding Response.','[Optional concise closing.]',gray=True)
    for reviewer in (1,2,3):
        d.add_page_break(); heading(d,f'Authors’ Response to Reviewer {reviewer}')
        box(d,'General Comments.','[Reviewer’s general comment, if provided.]')
        para(d,'Response: [Thank the reviewer and summarize the response.]')
        for n in ((1,2) if reviewer in (1,2) else (1,)):
            box(d,f'Comment {n}','[Insert the reviewer’s original comment.]',header=True)
            para(d,'Response: [Address the concern, state the action taken and cite the verified manuscript location. If no change was made, explain why.]')
            if reviewer==1 and n==2: box(d,'Revised text.','[Exact excerpt from the revised manuscript, if helpful.]',gray=True)
        if reviewer==1: box(d,'Concluding Response.','[Optional concise closing.]',gray=True)
    d.save(ASSETS/'response-letter-template.docx')

if __name__ == '__main__':
    ASSETS.mkdir(parents=True,exist_ok=True); cover(); response()
