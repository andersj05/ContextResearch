"""Build the four-page experiment report from frozen numeric evidence."""
from fractions import Fraction
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'experiments/dependency_memory/results/codebase_policy_2026-11-06'
OUT = ROOT / 'build/codebase-policy'


def main():
    report = json.loads((RUN / 'report.json').read_text())
    assert report['status'] == 'PASS'
    rows = {r['id']: r for r in report['records']}
    number = lambda v: float(Fraction(v))
    primary = [rows[f'{f}/uniform/h1/LNone/full'] for f in ('route', 'parity', 'local')]
    styles = {
        'title': ParagraphStyle('title', fontName='Helvetica-Bold', fontSize=26, leading=30, spaceAfter=16),
        'heading': ParagraphStyle('heading', fontName='Helvetica-Bold', fontSize=15, leading=19, spaceBefore=15, spaceAfter=8),
        'body': ParagraphStyle('body', fontName='Helvetica', fontSize=11, leading=15, spaceAfter=10),
        'small': ParagraphStyle('small', fontName='Helvetica', fontSize=9, leading=12, spaceAfter=9, textColor=colors.HexColor('#444444')),
        'cell': ParagraphStyle('cell', fontName='Helvetica', fontSize=9.6, leading=12.5),
        'headcell': ParagraphStyle('headcell', fontName='Helvetica-Bold', fontSize=9.6, leading=12.5, textColor=colors.white),
        'code': ParagraphStyle('code', fontName='Courier', fontSize=8.6, leading=12, spaceAfter=10),
    }
    story = []
    def p(text, style='body'):
        story.append(Paragraph(text, styles[style]))
    def h(text):
        p(text, 'heading')
    def table(headers, data, widths):
        cells = [[Paragraph(escape(str(x)), styles['headcell']) for x in headers]]
        cells += [[Paragraph(escape(str(x)), styles['cell']) for x in row] for row in data]
        t = Table(cells, colWidths=widths, repeatRows=1, hAlign='LEFT')
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#203B4D')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0F4F6')]),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#CCD2D6')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 9), ('RIGHTPADDING', (0, 0), (-1, -1), 9),
            ('TOPPADDING', (0, 0), (-1, -1), 10), ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ]))
        story.extend([t, Spacer(1, 11)])
    def page(title):
        if story:
            story.append(PageBreak())
        p(title, 'title')
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.HexColor('#555555'))
        canvas.drawString(54, 28, 'ContextResearch  |  Finite codebase policy experiment  |  November 6 2026')
        canvas.drawRightString(558, 28, str(doc.page))
        canvas.restoreState()

    page('What optimal inspection teaches us about codebase tools')
    p('Results from an executable finite experiment', 'heading')
    p('<b>The cheapest query depends on both its contents and its round-trip cost.</b> At the primary call price, a compact batch of definitions is optimal for the routed and adapter tasks. For the local task, the default reader is already optimal in cost.')
    p('We enumerated 72 small Python codebases, computed the exact best inspection policy, and compared it with the existing context reader. Both candidate repairs were executed in every version. All primary repairs succeed under both policies.')
    data = []
    names = {'route': 'Routed configuration', 'parity': 'Adapter parity', 'local': 'Local setting'}
    for row in primary:
        a, b = row['policies']['default_reader_first'], row['policies']['optimal']
        data.append([names[row['family']], f"{number(a['cost']):.3f}", f"{number(b['cost']):.3f}",
                     f"{100 * (1 - number(b['cost']) / number(a['cost'])):.2f}%"])
    table(['Task family', 'Default reader cost', 'Optimal cost', 'Reduction'], data, [171, 119, 107, 107])
    p('<b>Cost definition:</b> one synthetic unit per call plus one per 1,000 UTF-8 response bytes, including JSON overhead. Uniform priors; zero repair error required. These are not measured token or dollar savings.', 'small')
    h('What produced the primary gains')
    p('The optimal batch contains the relevant leaf definitions and omits the entry function and import scaffolding. The known finite model already supplies their meaning. A real agent may need that omitted code to understand the task or discover the leaves.')
    p('The best single bundle matches the exact optimum in every primary family. The primary improvement therefore comes from request content; it does not require a sophisticated adaptive sequence.')
    h('The research implication')
    p('We have a working calibration experiment for choosing information under costs. The next practical challenge is estimating which information matters on unfamiliar code, while charging for that estimation work.')

    page('When two narrow reads are better')
    p('The routed family has four backends. Only the selected backend determines the required repair. When there is no per-call overhead, the optimal policy first reads the route and then reads that backend alone.')
    table(['Step in a fresh-read example', 'Evidence returned', 'Compatible versions'], [
        ['Start', 'Known family and uniform prior', '64'],
        ['Read the routing definition', 'Selected route is 3', '16'],
        ['Read backend 3', 'Required value is 20', '8'],
        ['Choose the repair', 'return 20 passes execution', 'All eight require this repair'],
    ], [204, 185, 115])
    p('Three unused backend values remain unknown. The policy can finish because every remaining version accepts the same repair.')
    strategies = [('Adaptive route then selected backend', 'route/uniform/h1/LNone/atomic', 'optimal'),
                  ('Single compact bundle', 'route/uniform/h1/LNone/full', 'bundle_first'),
                  ('Default context request', 'route/uniform/h1/LNone/full', 'default_reader_first')]
    data = []
    for name, key, policy in strategies:
        v = rows[key]['policies'][policy]
        data.append([name, f"{number(v['calls']):g}", f"{number(v['bytes']):,.0f}",
                     f"{number(v['bytes']) / 1000:.3f}", f"{number(v['cost']):.3f}"])
    table(['Strategy', 'Calls', 'Bytes', 'Cost at h=0', 'Cost at h=1'], data, [180, 48, 84, 96, 96])
    p('At h=0, two narrow reads are cheapest. At h=1, paying for the second round trip outweighs their smaller output. The optimal choice becomes the single bundle.')
    h('Adaptation versus a fixed reading order')
    p('When the menu permits only individual leaf reads, the optimal route-dependent policy costs 3.759 at h=1. Even the best fixed leaf order costs 6.6075 and averages 3.5 calls. We checked all 120 orders and their best stopping rules. Both methods have zero repair error.')
    p('Allowing a combined request changes the answer again: the bundle costs 3.529. Tool granularity and query policy need to be evaluated together.', 'small')

    page('Two facts can matter only together')
    p('In the adapter family, the repair depends on the XOR of two independent endpoint bits. Each bit alone gives zero information about the repair. Together they give one bit.')
    p('repair = wire_polarity XOR peer_polarity', 'code')
    p('A one-step policy values a query by its immediate reduction in repair loss. With individual reads only, it stops without reading because neither first observation changes its immediate decision. The exact policy can account for the second read.')
    data = []
    for menu, policy, label in [('atomic', 'myopic', 'Atomic reads, one-step policy'),
                                 ('atomic', 'optimal', 'Atomic reads, exact policy'),
                                 ('full', 'myopic', 'Bundle allowed, one-step policy'),
                                 ('full', 'optimal', 'Bundle allowed, exact policy')]:
        v = rows[f'parity/uniform/h1/L16/{menu}']['policies'][policy]
        data.append([label, f"{number(v['calls']):g}", f"{100 * number(v['error']):g}%", f"{number(v['objective']):.3f}"])
    table(['Policy and available tools', 'Calls', 'Repair error', 'Cost plus error loss'], data, [246, 48, 89, 121])
    p('Uniform prior, overhead h=1, error penalty L=16. Expected objective equals reading cost plus 16 times error probability. Reused finite worlds are not independent trials.', 'small')
    p('A joint view lets the simple policy match the optimum. This is a concrete reason to consider combined tool responses: they can make complementary evidence available to a simpler decision rule.')
    h('Cases with no benefit or no inspection')
    p('The local-setting task ties in the primary comparison: the default view is already sufficient at the minimum cost. Some finite-penalty settings favor a guess. With a skewed routed prior, h=4 and L=4, the exact policy chooses the more probable repair without reading, accepts 12.5% error and has expected objective 0.5.')
    p('The zero-error experiment never permits that tradeoff. A useful controller needs an explicit correctness requirement or error cost.')

    page('What the experiment establishes')
    h('Exact within a declared model')
    p('The optimizer knows the finite hypotheses, prior, candidate repairs and possible observations. It does not know which version it is inspecting. It chooses from the same reader requests as the baselines. The default-reader baseline receives optimal continuation after its first request.')
    p('Exact rational Bellman recursion is checked by a separately implemented bottom-up calculation. All candidate repairs are also executed on the actual authored source. The saved comparison contains 144 configurations and 684 policy comparisons, covering 20,016 posterior-state checks and 87,864 alternative action values. Sixteen focused tests pass.')
    h('A channel that had to be controlled')
    p('A repository hash identifies a complete version in a known finite lookup table. The entry-only routed query has identical source across 64 versions, yet its original metadata has 64 distinct hashes. A shared adapter removes those hashes and global index metadata from every policy observation. Original packets remain available for audit.')
    p('This controls the finite experiment. It is not a recommendation to remove version hashes from ordinary coding tools.', 'small')
    h('Scope and next experiment')
    p('This is a restricted inspection optimum, not an optimum over all tool programs. The task semantics and two repairs are supplied by the finite model. Model construction and policy solving are offline costs. No language-model calls, unfamiliar-repository evaluation, monetary savings or practical Codex advantage have been established.')
    p('Next, compare a fixed reader, a simple bundle heuristic and an adaptive controller on fresh coding tasks. Count discovery, indexing, controller work, model usage, rereads and repairs, while independently grading correctness.')
    h('Reproduce and read further')
    p('python -m experiments.dependency_memory.codebase_policy.run --check<br/>python scripts/demo_codebase_policy.py --family route --overhead 0<br/>python scripts/demo_codebase_policy.py --family route --overhead 1', 'code')
    p('The repository findings, frozen protocol, exact model, raw packets, policy trees and per-version transcripts are linked from experiments/dependency_memory/codebase_policy/README.md.', 'small')
    p('The decision framework builds on established metareasoning: <link href="https://proceedings.mlr.press/r10/hay12a.html" color="#24566E">Hay, Russell, Tolpin and Shimony, Selecting Computations (UAI 2012)</link>. No novelty claim is made.', 'small')

    OUT.mkdir(parents=True, exist_ok=True)
    output = OUT / 'Optimal Codebase Inspection Findings.pdf'
    SimpleDocTemplate(str(output), pagesize=(612, 792), leftMargin=54, rightMargin=54,
        topMargin=46, bottomMargin=48, title='Optimal codebase inspection findings',
        author='ContextResearch').build(story, onFirstPage=footer, onLaterPages=footer)
    pdf = PdfReader(output)
    assert len(pdf.pages) == 4, f'Unexpected page count: {len(pdf.pages)}'
    assert all(len(p.extract_text()) > 500 for p in pdf.pages)
    print(json.dumps({'pdf': str(output), 'pages': len(pdf.pages)}))


if __name__ == '__main__':
    main()
