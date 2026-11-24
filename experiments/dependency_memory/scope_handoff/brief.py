"""Render the timing theorem and archive comparison as a two-page research brief."""

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

from .evidence import OUT
from .timing import OUT as TIMING
from ..paired_receipts.replay import read


def render():
    data = read(OUT)
    groups = data["group_change"]["cohorts"]["development"]["b8"]
    families = data["parameter_families"]["cohorts"]["development"]["b8"]
    summaries = data["group_change"]["summary"]
    extra = sum(c["all_pairs"].get("several_flips_in_one_group", 0)
                for name, c in summaries.items() if name != "nov16_round_one")
    round_extra = summaries["nov16_round_one"]["all_pairs"].get("several_flips_in_one_group", 0)
    path = OUT.parents[4] / "output/pdf/late-reference-test-scope.pdf"
    path.parent.mkdir(parents=True, exist_ok=True)
    page = Canvas(str(path), pagesize=letter, invariant=1, pageCompression=1)
    page.setTitle("How much must an agent remember about a test run?")
    page.setAuthor("ContextResearch")
    ink, muted, green, pale, line = map(HexColor, ("#162d31", "#40575b", "#00665c", "#edf5f1", "#bccfc9"))
    left, right = 42, 570

    def text(x, y, value, size=11, font="Helvetica", color=None):
        page.setFillColor(color or ink)
        page.setFont(font, size)
        page.drawString(x, y, value)

    def paragraph(x, y, value, width, size=11, leading=15):
        for row in simpleSplit(value, "Helvetica", size, width):
            text(x, y, row, size)
            y -= leading
        return y

    def rule(y):
        page.setLineWidth(0.6)
        page.setStrokeColor(line)
        page.line(left, y, right, y)

    timing = read(TIMING)
    timing_case = timing["archived_dictionary_sizes"]["development"]["b8"]
    example = timing["examples"]["all_subsets_1000"]
    text(left, 752, "ContextResearch", 11, "Helvetica-Bold", green)
    page.setFillColor(muted)
    page.setFont("Helvetica", 10)
    page.drawRightString(right, 752, "Codebase model 0.6   /   23 November 2026")
    rule(739)
    text(left, 697, "What if the reference arrives", 31, "Times-Bold")
    text(left, 660, "one step too late?", 31, "Times-Bold")
    paragraph(left, 628, "A coding agent sees 1,000 test verdicts. At most one differs from a later reference. A reviewer will name a protected subset and ask whether anything in it changed.", 521, 12, 17)
    rule(577)
    text(left, 554, "Minimum memory at the first handoff", 16, "Helvetica-Bold")
    text(left, 533, "Both workflows must eventually send one bit and neither can reread a test.", 10.5, color=muted)

    def timeline(y, steps, bits):
        text(left, y + 16, steps[0], 12, "Helvetica-Bold")
        text(left, y - 5, steps[1], 10.5, color=muted)
        page.setFillColor(green)
        page.setFont("Helvetica-Bold", 28)
        page.drawRightString(right, y + 2, f"{bits:,} bits")

    timeline(482, ("Reference before the one-bit cut", "Choose the scope, compare against the reference, send the answer."), example["early"])
    rule(461)
    timeline(417, ("Reference after the one-bit cut", "Choose the scope, send one bit, then receive the reference."), example["late"])
    rule(388)
    text(left, 360, "Why timing forces the difference", 15, "Helvetica-Bold")
    paragraph(left, 339, "With the reference available, a short checksum locates the one changed test. Without it, the outgoing bit must toggle whenever a protected test flips and stay fixed whenever another test flips. That forces the parity of the protected subset. To produce any requested parity, the earlier agent must retain all 1,000 independent verdicts.", 520, 11, 15)
    page.setFillColor(pale)
    page.roundRect(left, 154, right - left, 87, 7, fill=1, stroke=0)
    text(left + 14, 218, "Two tests can make the final bit impossible", 14, "Helvetica-Bold", green)
    paragraph(left + 14, 198, "If either protected test may flip alone or both may flip together, all three events should say changed. Toggling one bit twice returns it to its original value. Even keeping the entire first run cannot repair this last cut.", 496, 10.7, 14)
    paragraph(left, 121, f"For the ten recorded groups in one TOMLKit suite the corresponding first-cut costs are {timing_case['early_reference_parent_bits']} and {timing_case['late_reference_parent_bits']} bits. The next page tests what happens when several verdicts change together.", 519, 10.5, 14)
    rule(66)
    text(left, 45, "Fixed-width, zero-error mathematical model", 9, color=muted)
    page.drawRightString(right, 45, "1 / 2")
    page.showPage()

    text(left, 752, "ContextResearch", 11, "Helvetica-Bold", green)
    page.setFont("Helvetica", 10)
    page.setFillColor(muted)
    page.drawRightString(right, 752, "Codebase model 0.6   /   23 November 2026")
    rule(739)
    text(left, 696, "How much must an agent remember", 30, "Times-Bold")
    text(left, 661, "about a test run?", 30, "Times-Bold")
    paragraph(left, 631, "An agent saves a summary before it knows the reference run. A reviewer later asks which test group changed. The minimum memory depends on which verdicts can change together.", 521, 12, 17)
    rule(576)
    text(left, 552, "Minimum bits for an exact answer", 16, "Helvetica-Bold")
    text(left, 534, "TOMLKit PR 677  /  1,215 binary test cases  /  10 groups  /  zero rereads", 10, color=muted)
    values = [
        ("One test can change", groups["one_test_location_bits"]),
        ("Whole parameter families in one group", families["family_upper_bits"]),
        ("Any tests in one group", groups["upper_bits"]),
        ("Any tests in any groups", groups["tests"]),
    ]
    for j, (label, bits) in enumerate(values):
        y = 499 - 30 * j
        text(left, y, label, 10.3)
        page.setFillColor(pale)
        page.rect(252, y, 254, 9, fill=1, stroke=0)
        page.setFillColor(green)
        page.rect(252, y, 254 * bits / groups["tests"], 9, fill=1, stroke=0)
        page.setFont("Helvetica-Bold", 12)
        page.drawRightString(right, y - 1, f"{bits:,}")
    text(left, 381, "Why 881 bits?", 15, "Helvetica-Bold")
    paragraph(left, 359, "The largest groups have 680 and 201 tests. If a summary merged two runs that differ in both groups, a single reference could make either group the changed one. Every one of those 881 bits is necessary. A matching code attains the bound and recovers all the changed verdicts.", 522, 11, 15)
    text(left, 300, "An ordinary variable-length failure list stored these four actual runs in 2 or 140 bits.", 10, color=muted)
    page.setFillColor(pale)
    page.roundRect(left, 175, right - left, 105, 7, fill=1, stroke=0)
    text(left + 14, 257, "When test cases moved together", 14, "Helvetica-Bold", green)
    paragraph(left + 14, 236, "Twelve TOMLKit verdicts flipped in one group. A four-bit summary reported no change. Tracking parameter families captured all twelve there. On humanize, only two of 51 cases in one family flipped, and their representative stayed unchanged.", 496, 10.7, 15)
    text(left, 150, "What carried over", 14, "Helvetica-Bold")
    paragraph(left, 130, f"Allowing one whole group to change covered {extra} extra pairs in the first 132 comparisons and {round_extra} extra pairs in a separately checked round of 48 on previously used issues. These are archived test outcomes. The widths above are mathematical guarantees under the stated assumptions.", 521, 10.5, 14)
    rule(66)
    for x, label, url in ((left, "Upstream TOMLKit change", "https://github.com/python-poetry/tomlkit/pull/677"),
                          (188, "Mixed-code construction", "https://hrcak.srce.hr/en/file/207090")):
        text(x, 45, label, 9, color=green)
        page.linkURL(url, (x, 42, x + page.stringWidth(label, "Helvetica", 9), 55))
    page.setFillColor(muted)
    page.drawRightString(right, 45, "2 / 2")
    page.showPage()
    page.save()
    return path


if __name__ == "__main__":
    print(render())
