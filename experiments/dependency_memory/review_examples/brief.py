"""Build the one-page progress report from the two editor studies."""
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from ..repair_check_pilot.intake import ROOT, read
from .analysis import verify
from .common import OUT, PRIOR
from .repair import summarize as repair_summary


def render(interpretation, next_step):
    current = verify()
    repairs = repair_summary()
    assert repairs == read(OUT / "repair/summary.json")
    earlier = read(PRIOR / "summary.json")
    patches = [r for r in earlier["patches"] if r["id"].startswith("sympy-28696")]
    exposed = [r for r in patches if not r["id"].endswith("-without")]
    withheld = [r for r in patches if r["id"].endswith("-without")]
    destination = ROOT / "output/pdf/patch-handoff-research-brief.pdf"
    destination.parent.mkdir(exist_ok=True, parents=True)
    c = canvas.Canvas(str(destination), pagesize=letter, invariant=1, pageCompression=1)
    c.setTitle("What helped the next editor?")
    c.setAuthor("ContextResearch")
    ink, teal, quiet, rule, pale = map(HexColor, ("#182F35", "#00665D", "#435A60", "#B9CEC9", "#EAF4F0"))
    left, right = 44, 568

    def text(x, y, words, size=11, font="Helvetica", color=ink, align="left"):
        c.setFont(font, size)
        c.setFillColor(color)
        draw = {"left": c.drawString, "right": c.drawRightString, "center": c.drawCentredString}[align]
        draw(x, y, words)

    def paragraph(y, words, *, x=left, width=524, size=11, leading=15, color=ink):
        for line in simpleSplit(words, "Helvetica", size, width):
            text(x, y, line, size=size, color=color)
            y -= leading
        return y

    def line(y):
        c.setStrokeColor(rule)
        c.setLineWidth(0.65)
        c.line(left, y, right, y)

    def table(y, headers, rows, centers):
        c.setFillColor(pale)
        c.roundRect(left, y - 6, right - left, 21, 3, fill=1, stroke=0)
        text(left+9, y, headers[0], size=9.5, font="Helvetica-Bold", color=quiet)
        for x, header in zip(centers, headers[1:], strict=True):
            text(x, y, header, size=9.5, font="Helvetica-Bold", color=quiet, align="center")
        for label, *values in rows:
            y -= 23
            text(left+9, y, label, size=11)
            for x, value in zip(centers, values, strict=True):
                text(x, y, value, size=12.5, font="Helvetica-Bold", color=teal, align="center")
            line(y-7)
        return y - 27

    text(left, 752, "ContextResearch", size=11.5, font="Helvetica-Bold", color=teal)
    text(right, 752, "Research brief   /   25 November 2026", size=10, color=quiet, align="right")
    line(738)
    text(left, 700, "What helped the next editor?", size=34, font="Times-Bold")
    y = paragraph(674, "Changing the date of one SymPy test reversed which handoff looked successful. "
                  "The reviewer wanted an unevaluated denominator to display as 3². The old test required 9.",
                  size=12.5, leading=17)
    rows = []
    for name, date in (("Before the review change", "start"), ("After the review change", "next")):
        rows.append([name] + [f"{sum(r['historical'][date] for r in group)} / {len(group)}"
                              for group in (exposed, withheld)])
    y = table(y-17, ["Test on the same 18 patches", "Saw the decision", "Final message withheld"],
              rows, [333, 493])
    y = paragraph(y, "On the review's behavioral checks, the decision alone beat the full thread on NetworkX "
                  "(8/8 vs. 3/8), narrowly led on Click (6/6 vs. 5/6), and tied on SymPy (6/6 each). "
                  "All 12 SymPy model editors who saw the decision also broke five previously working reciprocals.",
                  size=10.6, leading=14.5)
    y -= 23
    text(left, y, "What helped once there was a patch to check?", size=18, font="Times-Bold")
    passing_public = sum(x["counts"]["public"] for s in current["cases"].values() for x in s["arms"].values())
    gate = read(OUT / "gate.json")
    accepted = sum(g["all"]["joint"]["targeted_example"]["false_accept"] +
                   g["all"]["joint"]["targeted_example"]["correct_accept"] for g in gate.values())
    y = paragraph(y-20, f"We chose one example per project after seeing earlier failures. On each project, "
                  f"none of the six editors shown that example matched all 48 historical outputs. Running it "
                  f"on the 36 patches flagged {passing_public-accepted} of {passing_public} that had passed the "
                  "review checks. The remaining patch missed eight of 96 further inputs.", size=10.6, leading=14.5)
    y = paragraph(y-5, "A second round used one faulty patch per project. All 16 fresh editors saw the expected "
                  "output. Half also saw what their patch actually printed. Each cell counts patches passing the review "
                  "checks and all 48 historical inputs.", size=10.6, leading=14.5)
    rows = []
    for case, name in (("click-2365", "Click choices"), ("sympy-28696", "SymPy powers")):
        arms = repairs["cases"][case]["arms"]
        rows.append([name] + [f"{arms[arm]['counts'].get('primary', 0)} / {arms[arm]['counts']['assigned']}"
                              for arm in ("reference", "measured")])
    y = table(y-15, ["Second edit", "Expected output only", "Expected and actual"], rows, [334, 493])
    y = paragraph(y, interpretation, size=10.6, leading=14.5)
    y -= 18
    text(left, y, "What is worth publishing?", size=18, font="Times-Bold")
    y = paragraph(y-19, "We have a reproducible case in which grading with an obsolete test rewards withholding a useful review "
                  "decision. The new experiments show which failures an executable example can expose and how "
                  "far a second editor gets with that evidence.",
                  size=10.6, leading=14.5)
    y -= 6
    y = paragraph(y, next_step, size=10.6, leading=14.5)
    y -= 10
    text(left, y, "An earlier baseline worth keeping", size=11.5, font="Helvetica-Bold", color=teal)
    y = paragraph(y-16, "In a separate 72-handoff experiment, a plain command log supplied 18/36 answers "
                  "without rerunning a command. A rule that kept only slower commands supplied 9/36. "
                  "All 72 answers were correct after reruns.", size=10.3, leading=13.5)
    if y < 57:
        raise ValueError(f"Body collided with the footer ({y:.1f})")
    line(49)
    text(left, 32, "Original reviews", size=9, color=quiet)
    x = left + 75
    for label, url in (("NetworkX #7750", "https://github.com/networkx/networkx/pull/7750"),
                       ("Click #2365", "https://github.com/pallets/click/pull/2365#issuecomment-1614987153"),
                       ("SymPy #28696", "https://github.com/sympy/sympy/pull/28696#discussion_r2598421170")):
        width = c.stringWidth(label, "Helvetica", 9)
        text(x, 32, label, size=9, color=teal)
        c.linkURL(url, (x, 29, x+width, 42), relative=0)
        x += width + 14
    text(right, 32, "One model  /  Selected cases", size=9, color=quiet, align="right")
    c.showPage()
    c.save()
    return destination


if __name__ == "__main__":
    print(render(
        "The four passing SymPy repairs still omitted parentheses around the fraction 2/3 on the wider test. "
        "On Click, restoring the previous Git method directly matched all 144 grading inputs with no model call.",
        "Next, select checks on unfamiliar reviews before opening the eventual fixes. Count the time and "
        "tokens spent finding each check, and compare the resulting patches with direct Git restoration."
    ))
