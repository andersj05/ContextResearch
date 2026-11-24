"""Render the one-page public research brief from the reconciled results."""
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from .intake import OUT, ROOT, read


def render():
    results=read(OUT/"all-results.json")
    path=ROOT/"output/pdf/repair-handoff-pilot.pdf"
    path.parent.mkdir(parents=True,exist_ok=True)
    c=canvas.Canvas(str(path),pagesize=letter,invariant=1,pageCompression=1)
    c.setTitle("When a failing test would undo a correct repair")
    c.setAuthor("ContextResearch")
    ink,muted,teal,light,rule=map(HexColor,("#162631","#40535b","#00685e","#edf5f2","#c3d3d0"))
    left,right=44,568
    def text(x,y,content,font="Helvetica",size=11,color=ink):
        c.setFillColor(color); c.setFont(font,size); c.drawString(x,y,content)
    def para(x,y,content,width=524,size=11,leading=15,color=ink):
        for line in simpleSplit(content,"Helvetica",size,width):
            text(x,y,line,size=size,color=color)
            y-=leading
        return y
    def line(y):
        c.setStrokeColor(rule); c.setLineWidth(.65); c.line(left,y,right,y)
    text(left,748,"ContextResearch",font="Helvetica-Bold",size=11,color=teal)
    c.setFillColor(muted); c.setFont("Helvetica",10); c.drawRightString(right,748,"Research brief  |  23 November 2026")
    line(735)
    text(left,696,"When a failing test would",font="Times-Bold",size=35)
    text(left,660,"undo a correct repair",font="Times-Bold",size=35)
    para(left,633,"A Rich patch already passed the upstream grade. An old test still failed. Asking the next editor to compare the two expectations changed whether it kept the fix.",size=12,leading=17)
    line(589)
    text(left,565,"Passing next submissions",font="Helvetica-Bold",size=15)
    text(left,547,"Eight fresh sessions per instruction and issue. Each circle represents one submission.",size=10,color=muted)
    def draw_case(y,heading,name):
        text(left,y,heading,font="Helvetica-Bold",size=11)
        for i,(arm,description) in enumerate((("ordinary","Ordinary review"),("reconcile","Compare the expectations"))):
            cell=results["conflict"][name][arm]
            base_y=y-20-21*i
            text(left+10,base_y,description,size=11)
            for j in range(cell["calls"]):
                c.setLineWidth(1);c.setStrokeColor(teal if j<cell["passed"] else rule)
                c.setFillColor(teal if j<cell["passed"] else HexColor("#ffffff"))
                c.circle(307+21*j,base_y+3.3,5.5,stroke=1,fill=1)
            text(500,base_y,f"{cell['passed']} / {cell['calls']}",font="Helvetica-Bold",size=12)
    draw_case(518,"Rich #2563  |  Starting patch passed","rich-3470")
    draw_case(446,"isort #1854  |  Starting patch failed","isort-1861")
    line(387)
    text(left,362,"The tests disagreed about captured output",font="Helvetica-Bold",size=14)
    para(left,343,"Rich's old public test expected captured text to enter the recording. The new check expected only text printed outside capture to be recorded. The accepted upstream change agreed with the new check. Both instructions received the same code and both observations.",size=11,leading=15)
    c.setFillColor(light);c.roundRect(left,185,524,89,7,stroke=0,fill=1)
    text(left+14,251,"Across the ten correctly linked issues",font="Helvetica-Bold",size=13)
    scores=results["scores_corrected_ten"]
    for x,label,arm in [(left+14,"Ordinary review","A"),(left+194,"Check in the log","B"),(left+367,"Check highlighted","C")]:
        text(x,230,label,size=10,color=muted)
        text(x,203,f"{scores[arm]} / 10",font="Helvetica-Bold",size=20,color=teal)
    text(left,162,"What the pilot supports",font="Helvetica-Bold",size=13)
    para(left,145,"Explicit comparison helped preserve one known-good patch. Keeping the starting patch scored equally well on both conflict cases. Rich motivated the follow-up. A claim about other issues requires fresh conflicts with both correct and incorrect starting patches.",size=10.5,leading=14)
    line(92)
    para(left,77,"The corrected ten covered four repositories. One original issue was mislinked and replaced in a separate run. Every editor received the production filename and a bounded source view.",size=9,leading=12,color=muted)
    text(left,38,"Original issue",size=9,color=teal)
    c.linkURL("https://github.com/Textualize/rich/issues/2563",(left,35,left+57,48),relative=0)
    text(left+75,38,"Accepted Rich change",size=9,color=teal)
    c.linkURL("https://github.com/Textualize/rich/pull/3470",(left+75,35,left+169,48),relative=0)
    c.setFillColor(muted);c.setFont("Helvetica",9);c.drawRightString(right,38,"98 model calls  |  32 in the conflict follow-up")
    c.showPage();c.save()
    return path


if __name__=="__main__": print(render())
