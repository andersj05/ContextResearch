"""Render the measured pathspec configuration matrix as a one-page PDF."""

from collections import Counter
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

from ..paired_receipts import replay
from .two_bit_evidence import OUT


def render():
    observed = replay.read(OUT.with_name("backend-recovery.json"))
    evidence = replay.read(OUT)
    output = OUT.parents[4] / "output/pdf/what-a-skipped-test-verified.pdf"
    output.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(output), pagesize=letter, invariant=1, pageCompression=1)
    c.setTitle("What a skipped test verified")
    c.setAuthor("ContextResearch")
    ink, muted, green, red, rule, tint = [HexColor(x) for x in
        ("#182c30", "#425a60", "#006558", "#9f3930", "#bdcecc", "#eaf3f0")]

    def text(x, y, s, size=11, font="Helvetica", color=ink):
        c.setFont(font, size)
        c.setFillColor(color)
        c.drawString(x, y, s)

    def para(y, s, size=11, width=514, x=46, leading=15.5):
        for line in simpleSplit(s, "Helvetica", size, width):
            text(x, y, line, size)
            y -= leading
        return y

    def line(y):
        c.setStrokeColor(rule)
        c.setLineWidth(0.55)
        c.line(46, y, 566, y)

    text(46, 750, "ContextResearch", 11, "Helvetica-Bold", green)
    text(392, 750, "RESEARCH NOTE  /  24 NOV 2026", 9, color=muted)
    line(735)
    text(45, 690, "What a skipped test verified", 32, "Times-Bold")
    para(660, "Three coding agents submitted repairs for a directory-matching bug in pathspec. "
         "All three test commands exited successfully. Each saved grade marked the regression test as skipped.")
    text(46, 594, "The unchanged test, with its optional backends restored", 16, "Helvetica-Bold")
    para(573, "Each cell contains two comparisons, one for PathSpec and one for GitIgnoreSpec. "
         "The columns use the original code, the accepted upstream fix and the three saved agent patches.", 10.2, leading=14)
    xpos = [205, 278, 351, 424, 497]
    headers = ["Original", "Upstream", "Adaptive", "Batch", "Reader"]
    text(50, 525, "Backend configuration", 9, "Helvetica-Bold", muted)
    for x, label in zip(xpos, headers):
        text(x, 525, label, 9, "Helvetica-Bold", muted)
    line(515)
    by_role = {}
    for role, run in observed["with"]["variants"].items():
        bins = {}
        for event in run["events"]:
            contexts = event["contexts"]
            if len(contexts) == 2:
                label = contexts[0]["labels"][0]
                bins.setdefault(label, Counter())[event["status"]] += 1
        by_role[role] = bins
    for i, backend in enumerate(by_role["base"]):
        y = 497 - i * 23
        if i in (2, 5):
            line(y + 15)
        text(50, y, backend, 10.3)
        for x, role in zip(xpos, ("base", "upstream", "adaptive", "batch", "reader")):
            counts = by_role[role][backend]
            passed = counts.get("passed", 0)
            if sum(counts.values()) != 2 or passed not in (0, 2):
                raise ValueError("The matrix needs a cell for a mixed outcome")
            text(x, y, "2 passed" if passed else "2 failed", 9.5, "Helvetica-Bold", green if passed else red)
    line(322)
    para(303, "With only the simple backend available, the original code failed four comparisons. Each repair passed "
         "those four, while six optional configurations reported skips. A single grade row lost that distinction.",
         10.2, leading=14)
    c.setFillColor(tint)
    c.roundRect(46, 157, 520, 80, 6, fill=1, stroke=0)
    audits = [row["counts"] for row in evidence["regression_coverage"].values()]
    whole = sum(row["green_all"] for row in audits)
    partial = sum(row.get("green_some", 0) for row in audits)
    text(60, 211, f"{whole} of {whole + partial} green runs", 17, "Helvetica-Bold", green)
    para(189, "recorded passes for every previously failing named test. All three exceptions came from this one issue. "
         "The wider audit covered 56 candidate grades across 16 issues in eight repositories.", 10.3, 484, 60, 14)
    text(46, 129, "What to retain at a handoff", 13, "Helvetica-Bold")
    para(109, "Record the configuration, class, outcome and reason for each skipped subtest. The next engineer can "
         "see which behavior was exercised and which backend to run.", 10.4, leading=14)
    line(64)
    for x, label, url in [(46, "Upstream test change", "https://github.com/cpburnz/python-pathspec/pull/147"),
                          (181, "unittest result callbacks", "https://docs.python.org/3/library/unittest.html#unittest.TestResult.addSubTest")]:
        text(x, 43, label, 9, color=green)
        c.linkURL(url, (x, 40, x + c.stringWidth(label, "Helvetica", 9), 54))
    text(402, 43, "Windows x64 / CPython 3.12.4", 9, color=muted)
    c.showPage()
    c.save()
    return output


if __name__ == "__main__":
    print(render())
