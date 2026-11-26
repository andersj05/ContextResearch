"""Render the short portfolio brief from the recorded localization outcomes."""
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

from .comparison import verify
from .records import OUT, ROOT, read


def render():
    results = verify()
    cases = [results[name]["totals"] for name in ("february","june")]
    score = [read(p/"summary.json")["overall"]["scores"]["2"] for p in (OUT,OUT/"june")]
    out = ROOT/"output/pdf/agent-research-decisions-2026-11-26.pdf"
    out.parent.mkdir(parents=True,exist_ok=True)
    c = Canvas(str(out),pagesize=letter,invariant=1,pageCompression=1)
    c.setTitle("What helps a coding agent?")
    c.setAuthor("ContextResearch")
    ink,teal,muted,rule,pale = map(HexColor,("#173237","#00685D","#435D61","#B9CFCB","#E9F3EF"))
    left,right=44,568

    def label(x,y,value,size=11,font="Helvetica",color=ink,align="left"):
        c.setFillColor(color)
        c.setFont(font,size)
        {"left":c.drawString,"right":c.drawRightString,"center":c.drawCentredString}[align](x,y,value)

    def paragraph(y,value,*,x=left,width=524,size=10.6,leading=14.1):
        for line in simpleSplit(value,"Helvetica",size,width):
            label(x,y,line,size)
            y-=leading
        return y

    def line(y):
        c.setStrokeColor(rule)
        c.setLineWidth(0.6)
        c.line(left,y,right,y)

    def finding(y,heading,summary):
        label(left,y,heading,size=10.5,font="Helvetica-Bold",color=teal)
        return paragraph(y,summary,x=156,width=412,size=10.6,leading=14.0)-9

    label(left,752,"ContextResearch",11.5,"Helvetica-Bold",teal)
    label(right,752,"Research decisions   /   26 November 2026",10,color=muted,align="right")
    line(738)
    label(left,701,"What helps a coding agent?",34,"Times-Bold")
    y=paragraph(677,"Grouping edits saved tokens when the requests were known up front. On unfamiliar reviews, "
                "a simple two-file choice left little room for a better ranking.",size=12.1,leading=16.5)
    y-=11
    y=finding(y,"Batch related edits","On 32 functions with authored bugs, batching same-file edits with full source used 35.97% fewer tokens than serial edits. All 32 suites still passed.")
    y=finding(y,"Keep a plain log","In 72 bounded handoffs, a plain command log answered 18/36 without a rerun. Keeping only slower commands answered 9/36. All 72 were correct after reruns.")
    y=finding(y,"Check the grader","On the same 18 SymPy patches, an old test rewarded withholding the review decision. The revised test rewarded showing it. This is worth a short technical note.")
    y=finding(y,"Finite proof","In the uniform four-bit example with a delayed query, shrinking from two bits to one gives exact error 9/32. Three initial bits reach 1/4. Agent tokens require a separate model.")

    y-=12
    label(left,y,"Where should the next editor look?",20,"Times-Bold")
    y=paragraph(y-19,"We screened 640 merged changes across Go, Dart, Chromium and Gerrit. In 69 handoffs "
                "we could compare the file list with the next nonempty patch on the same base. Each cell "
                "counts handoffs covering every file that contributor went on to edit.",size=10.5,leading=14.0)
    y-=14
    c.setFillColor(pale)
    c.roundRect(left,y-6,right-left,20,3,fill=1,stroke=0)
    label(left+8,y,"Which files to open",9.5,"Helvetica-Bold",muted)
    for x,month,i in [(422,"February",0),(525,"June",1)]:
        label(x,y,f"{month} ({cases[i]['cases']})",9.5,"Helvetica-Bold",muted,align="center")
    table=[
        ("Two files with the most changed lines",[s["diff"]["complete"] for s in score]),
        ("Latest reviewer file, then fill by diff size (two)",[v["two"] for v in cases]),
        ("Multiple reviewer files, then fill by diff size (two)",[s["review"]["complete"] for s in score]),
        ("Best possible two, given the next patch in advance",[v["oracle_two"] for v in cases]),
        ("Latest reviewer file, then fill by diff size (three)",[v["three"] for v in cases])]
    for name,nums in table:
        y-=21
        label(left+8,y,name,10.3)
        for x,n in zip([422,525],nums,strict=True):
            label(x,y,str(n),11,"Helvetica-Bold",teal,align="center")
        line(y-5)
    y-=23
    y=paragraph(y,"A perfect two-file ranking could add at most 4.35 percentage points in February and 8.70 in June. "
                "Both fall short of the ten-point gain we required. Of the 22 misses, four were ordering errors, "
                "eight needed more slots and ten touched a file outside the diff. Fourteen of the 15 outside files already existed. "
                "The visible comments named only two by filename.",size=10.7,leading=14)
    y=paragraph(y-6,"A third slot cost 26 extra opens for three additional complete lists in February, "
                "and ten extra opens for one in June. How much rework this would save a live agent is unknown.",
                size=10.7,leading=14)
    y-=11
    label(left,y,"The next test worth paying for",18,"Times-Bold")
    y=paragraph(y-18,"Can a cheap search from a reviewed symbol or failing test lead an agent to a missed "
                "file in time to improve its patch? Compare with ordinary repository search. Count discovery "
                "time and rework, and run independent tests on the final patch.",size=10.7,leading=14)
    if y<55:
        raise ValueError(f"Body reached the footer at {y:.1f}")
    line(47)
    label(left,31,"Original cases",9,color=muted)
    x=left+70
    for caption,url in [("Dart review","https://dart-review.googlesource.com/c/sdk/+/354880/2..3/runtime/tests/vm/dart/exported_symbols_test.dart"),
                        ("SymPy review","https://github.com/sympy/sympy/pull/28696#discussion_r2598421170")]:
        label(x,31,caption,9,color=teal)
        w=c.stringWidth(caption,"Helvetica",9)
        c.linkURL(url,(x,28,x+w,40),relative=0)
        x+=w+15
    label(right,31,"Review replay used zero model calls",9,color=muted,align="right")
    c.showPage()
    c.save()
    return out


if __name__=="__main__":
    print(render())
