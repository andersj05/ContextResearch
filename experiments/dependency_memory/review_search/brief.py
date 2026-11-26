"""Render the one-page decision brief from the checked editor and collision records."""
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas
from .capture import OUT,ROOT,read


def main():
    summary=read(OUT/'restart/summary.json'); rows=summary['arms']; collision=read(OUT/'restart/collision.json')
    assert collision['best_correct']==2 and collision['inputs']==4
    out=ROOT/'output/pdf/review-search-2026-11-26.pdf';out.parent.mkdir(parents=True,exist_ok=True)
    c=Canvas(str(out),pagesize=letter,invariant=1,pageCompression=1);c.setTitle('Where should an editor start?');c.setAuthor('ContextResearch')
    ink,teal,muted,rule,pale,amber=[HexColor(s) for s in ('#162E32','#006B60','#455D60','#BDCDCA','#EAF3F0','#8B471E')]
    left,right=44,568
    def text(x,y,value,size=11,font='Helvetica',color=ink,align='left'):
        c.setFont(font,size);c.setFillColor(color)
        {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,str(value))
    def paragraph(y,value,width=524,size=11,leading=15):
        for line in simpleSplit(value,'Helvetica',size,width):
            text(left,y,line,size);y-=leading
        return y
    def line(y):
        c.setLineWidth(.6);c.setStrokeColor(rule);c.line(left,y,right,y)

    text(left,751,'ContextResearch',12,'Helvetica-Bold',teal);text(right,751,'Coding agent research  /  26 November 2026',10,color=muted,align='right');line(738)
    text(left,699,'Where should an editor start?',34,'Times-Bold')
    y=paragraph(671,'On the three reviews where every editor submitted, ordinary and function-guided search each passed 4 of 6 final patches. Starting from the failing example passed 3 of 6.',size=13,leading=17)
    y-=20;text(left,y,'Four unseen reviews, eight assignments per method',18,'Times-Bold');y-=25
    c.setFillColor(pale);c.roundRect(left,y-8,right-left,23,3,stroke=0,fill=1)
    labels=[('Search method',left+8,'left'),('First pass',287,'center'),('Final pass',355,'center'),('Reworked',423,'center'),('Median time',559,'right')]
    for s,x,align in labels:text(x,y,s,10,'Helvetica-Bold',teal,align)
    for key,name in [('ordinary','Ordinary'),('function','Reviewed function'),('test','Failing example')]:
        y-=28;v=rows[key];text(left+8,y,name,11,'Helvetica-Bold')
        for x,k in [(287,'wide_first'),(355,'wide_final'),(423,'rework')]:text(x,y,str(v[k])+'/8',11,align='center')
        text(559,y,f"{v['total_seconds']['median']:.1f} s",11,align='right');line(y-9)
    y=paragraph(y-30,'Both ordinary editors on the fourth review stopped before submitting. Those two interruptions account for the entire apparent advantage of function-guided search. Times include lookup, model calls, edits and public rechecking.',size=10.5,leading=14)
    y-=17;text(left,y,'Finding an outside file did not improve this repair',18,'Times-Bold');y-=20
    y=paragraph(y,"Both guided searches surfaced the same existing permutation-test file on both repeats. Ordinary search never surfaced it. Each method passed the contributor's regression tests once in two attempts. All six patches failed the wider grade, as did the human successor.",size=10.8,leading=14.6)
    y-=17;text(left,y,'A timestamp fix was impossible at the chosen site',18,'Times-Bold');y-=21
    y=paragraph(y,'One editor added a Boolean check to a helper outside the diff. It worked in seconds mode. In milliseconds mode a wrapper converted the input before the helper saw it.',size=10.8,leading=14.6)
    y-=9;c.setFillColor(pale);c.roundRect(left,y-46,right-left,54,3,fill=1,stroke=0)
    text(left+12,y-9,'Original inputs',10,'Helvetica-Bold',teal);text(218,y-9,'Value at helper',10,'Helvetica-Bold',teal);text(362,y-9,'Required outcomes',10,'Helvetica-Bold',teal)
    for dy,leftcol,mid in [(25,'False and integer 0','0.0'),(39,'True and integer 1','0.001')]:
        text(left+12,y-dy,leftcol,10.5);text(218,y-dy,mid,10.5);text(362,y-dy,'Reject Boolean, accept integer',10.5)
    y-=65;y=paragraph(y,'Any decision based only on that argument gets exactly 2 of these 4 inputs right. A milliseconds check caught the incomplete patch on replay. The extra check took a median 0.74 seconds.',size=10.8,leading=14.6)
    y-=12;text(left,y,'Research decision',10,'Helvetica-Bold',amber)
    y=paragraph(y-16,'Keep ordinary search as the baseline. The stronger research lead is testing whether a proposed edit site can still distinguish inputs the review requires it to treat differently.',size=11,leading=14.7)
    if y<49: raise ValueError(f'Content reaches the footer: {y}')
    line(45);text(left,29,'24 fresh assignments in the corrected block. An earlier failed launch produced no patches.',8.7,color=muted)
    text(right,29,'1 / 1',8.7,color=muted,align='right');c.save()
    print(out)


if __name__=='__main__': main()
