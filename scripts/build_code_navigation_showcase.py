"""Build the PDF showcase and portable toolkit from verified offline examples.

Run with the Codex bundled Python runtime (reportlab and pypdf required).
Generated documents and archives remain under ignored build/code-navigation.
"""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import zipfile
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted, Flowable
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'experiments/dependency_memory/code_navigation'
RUN = ROOT / 'experiments/dependency_memory/results/code_navigation_2026-11-05'
OUT = ROOT / 'build/code-navigation'
WIDTH = 504
STYLES = {
    'title': ParagraphStyle('Title', fontName='Helvetica-Bold', fontSize=28, leading=32, textColor=colors.black, spaceAfter=14),
    'h1': ParagraphStyle('Heading1', fontName='Helvetica-Bold', fontSize=21, leading=26, spaceAfter=14, textColor=colors.black),
    'h2': ParagraphStyle('Heading2', fontName='Helvetica-Bold', fontSize=12, leading=16, spaceBefore=13, spaceAfter=6, textColor=colors.black),
    'body': ParagraphStyle('Body', fontName='Helvetica', fontSize=10.6, leading=14.7, spaceAfter=9, textColor=colors.HexColor('#222222')),
    'small': ParagraphStyle('Small', fontName='Helvetica', fontSize=9, leading=12, spaceAfter=8, textColor=colors.HexColor('#444444')),
    'cell': ParagraphStyle('Cell', fontName='Helvetica', fontSize=9.2, leading=12.2, spaceAfter=0),
    'headcell': ParagraphStyle('HeadCell', fontName='Helvetica-Bold', fontSize=9.2, leading=12.2, textColor=colors.white),
    'numbercell': ParagraphStyle('NumberCell', fontName='Helvetica', fontSize=9.2, leading=12.2, alignment=TA_CENTER),
    'code': ParagraphStyle('Code', fontName='Courier', fontSize=8.6, leading=12, leftIndent=6, spaceBefore=3, spaceAfter=11),
}


def para(text, style='body'):
    return Paragraph(text, STYLES[style])


def table(headers, rows, widths):
    data = [[para(escape(str(x)), 'headcell') for x in headers]]
    data += [[para(escape(str(x)), 'numbercell' if str(x).replace(',', '').isdigit() else 'cell') for x in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#233C50')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F1F5F7')]),
        ('GRID', (0, 0), (-1, -1), .5, colors.HexColor('#D9D9D9')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    return t


class Route(Flowable):
    def __init__(self):
        Flowable.__init__(self)
        self.width, self.height = WIDTH, 74

    def draw(self):
        c = self.canv
        labels = [('submit_order', 'api.py'), ('checkout', 'checkout.py'), ('total', 'pricing.py'),
                  ('subtotal', 'pricing.py'), ('validate_quantity', 'pricing.py')]
        for n, (name, file) in enumerate(labels):
            x = n * 102
            c.setStrokeColor(colors.HexColor('#66808E'))
            c.setFillColor(colors.HexColor('#F1F5F7'))
            c.roundRect(x, 17, 84, 42, 4, fill=1, stroke=1)
            c.setFillColor(colors.black)
            c.setFont('Helvetica-Bold', 7.6)
            c.drawCentredString(x + 42, 42, name)
            c.setFont('Helvetica', 7.6)
            c.drawCentredString(x + 42, 28, file)
            if n < 4:
                c.setStrokeColor(colors.HexColor('#315C70'))
                c.line(x+86, 38, x+99, 38)
                c.line(x+95, 41, x+99, 38)
                c.line(x+95, 35, x+99, 38)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#555555'))
    canvas.drawString(54, 30, 'ContextResearch  |  Code navigation prototypes  |  November 5 2026')
    canvas.drawRightString(558, 30, str(doc.page))
    canvas.restoreState()


def main():
    report = json.loads((RUN / 'development_checks.json').read_text(encoding='utf-8'))
    assert report['status'] == 'PASS' and report['cli_invocations'] == 30
    assert report['source_sha256']['nav.py'] == hashlib.sha256((PACKAGE / 'nav.py').read_bytes()).hexdigest()
    examples = {c['case']: c for c in report['examples']}
    saved = lambda name: json.loads((RUN / 'examples' / (name + '.json')).read_text(encoding='utf-8'))
    batch = saved('dev1-batch')['items'][0]
    shop_map, shop_tests = saved('authored-shop-map'), saved('authored-shop-tests')
    OUT.mkdir(parents=True, exist_ok=True)
    story = []
    def p(text, style='body'):
        story.append(para(text, style))
    def code(text):
        story.append(Preformatted(text, STYLES['code']))
    def heading(text):
        p(text, 'h2')
    def page(title):
        story.append(PageBreak())
        p(title, 'h1')

    p('Five tools for navigating<br/>Python codebases', 'title')
    p('Prototype showcase and testing priorities', 'h2')
    p('Prepared for ContextResearch  |  November 5, 2026', 'small')
    p('<b>Start by testing the bounded context reader and repository map.</b> They address the clearest problems in our first Codex pilot: finding the right code, returning manageable source views, and making the helper useful enough for the agent to choose it.')
    p('We now have five runnable commands in one portable Python script. The order below reflects expected usefulness, ease of evaluation, and the risk of misleading the agent. It is an engineering judgment, not a measured performance ranking.')
    story.append(table(['Rank', 'Tool', 'Question the agent can ask'], [
        ['1', 'Bounded context reader', 'Show me this definition and relevant supporting code within a fixed response size.'],
        ['2', 'Repository map', 'Where should I start looking for this behavior?'],
        ['3', 'Impact tracer', 'What references this code and what does this code reference?'],
        ['4', 'Test finder', 'Which existing tests should I inspect or run first?'],
        ['5', 'Change batch planner', 'Which requested edits need coordination and can share context?'],
    ], [44, 146, 314]))
    story.append(Spacer(1, 8))
    heading('What has been demonstrated')
    p('The toolkit passes 21 focused invariant tests and 30 local CLI demonstrations across five saved public codebase snapshots and one small authored example. Each demonstrated response stays within 12,000 UTF-8 bytes. No new model calls were made.')
    p('The first pilot gave Codex an optional helper; no episode invoked its grouping command. These new tools improve the interfaces we can test. Whether they improve patch correctness, total token use, or completion time remains open.', 'small')

    page('1 Bounded context reader')
    p('<b>Best first experiment.</b> Give the agent an exact function or method, its visible supporting code, original line numbers, and explicit follow-up locations. Avoid returning an entire large file simply because unrelated code is hard to analyze.')
    heading('How it works')
    p('The reader starts with named definitions, follows a limited number of statically resolved reference steps, and includes imports, relevant module assignments, and class headers. It supports cross-file links that the index can resolve. Conditional definitions are marked as uncertain rather than triggering a whole-file fallback.')
    code('python nav.py --root example context total --max-bytes 6000\npython nav.py --root example context total --depth 2')
    heading('Actual development outputs')
    rows = []
    labels = {'dev1': 'running_mean', 'dev2': 'constrained_batches', 'dev3': 'interpose', 'dev4': 'partition_all', 'dev5': 'SpooledStringIO.seek'}
    for key in CASE_ORDER:
        r = examples[key]['commands'][1]
        rows.append([labels[key], f"{r['target_file_bytes']:,}", f"{r['selected_source_bytes']:,}", f"{r['response_bytes']:,}"])
    story.append(table(['Requested definition', 'File bytes', 'Source bytes returned', 'Whole JSON response bytes'], rows, [169, 83, 121, 131]))
    story.append(Spacer(1, 8))
    p('On constrained_batches, the original helper fell back to the 174,587-byte module. The new command returns 2,721 source bytes inside an 8,835-byte response. This is a different, explicitly partial reading policy; completeness and agent benefit have not been established.', 'small')
    heading('What the agent sees when a view is too large')
    p('The response preserves its size limit and reports omitted items or a next_start_line. The agent can continue reading from that line or use an ordinary file read. Byte counts include serialization overhead; they are not token counts.')
    heading('Main risk and test')
    p('A small packet can omit a relevant runtime dependency. Test whether the agent follows uncertainty and continuation fields, reads less irrelevant code overall, and still produces patches that pass an independent regression suite.')

    page('2 Repository map')
    p('<b>Best companion to the reader.</b> An agent cannot request a useful excerpt until it knows which file and definition matter. The map provides a compact starting point with exact identifiers that the other tools accept.')
    heading('What is implemented')
    p('The command ranks Python functions, classes, and methods using matches in names, paths, docstrings, and source. Results include signatures, line ranges, file hashes, and matched terms. It supports partial name matches and pagination. This is lexical search, not embedding-based semantic retrieval.')
    code('python nav.py --root example map --query total\npython nav.py --root example map --query "order amount"')
    heading('Actual example result')
    story.append(table(['Rank', 'Definition', 'Location'], [[str(n+1), x['name'], x['path'] + ':' + str(x['lines'][0])] for n, x in enumerate(shop_map['items'])], [44, 152, 308]))
    story.append(Spacer(1, 8))
    p('The returned ID shop/pricing.py:total@16 can be passed directly to context, impact, or tests. A map query therefore becomes the first step of a concrete navigation path, rather than a summary the agent must translate back into file locations.')
    heading('Why this might help')
    p('The agent can inspect several plausible entry points without reading every candidate file in full. Signatures and paths help it choose the next read. The value should be measured against ordinary search; an extra map call that repeats an already-obvious answer is overhead.')
    heading('Main risk and test')
    p('A vague issue description may use different words from the code. Measure whether a known relevant definition appears in the first few results, how many follow-up reads are required, and whether total task usage improves. The development examples use known targets and do not establish open-ended issue localization.')
    p('Design precedent: Aider already provides selected repository maps and ranks context using dependency graphs. Our prototype makes a narrower Python index easy to inspect and compare [1].', 'small')

    page('3 Impact tracer')
    p('<b>Most useful for changes that cross file boundaries.</b> Show the agent why a definition matters elsewhere, with the source location for each inferred reference. This can expose a caller that ordinary keyword search misses because it uses an import alias.')
    code('python nav.py --root example impact total --depth 3')
    heading('An observed route in the authored example')
    story.append(Route())
    p('Arrows show static references. The tool resolves checkout\'s order_total alias to pricing.total and follows the route back to submit_order. It also reports preview and relevant test functions as incoming references.', 'small')
    story.append(table(['Result', 'Direction from total', 'Reference distance'], [
        ['checkout and preview', 'Incoming', '1'],
        ['submit_order', 'Incoming', '2'],
        ['subtotal', 'Outgoing', '1'],
        ['validate_quantity', 'Outgoing', '2'],
    ], [220, 174, 110]))
    story.append(Spacer(1, 8))
    heading('What makes the output useful')
    p('Each route contains the caller, referenced definition, expression, and line number. The agent can open the evidence instead of trusting a free-form explanation. Unresolved calls remain visible. Each invocation builds a fresh index; an optional expected snapshot hash rejects changed source.')
    heading('Main risk and test')
    p('Runtime dispatch, dependency injection, monkey patches, imported external packages, and some aliases are outside this resolver. An empty result means no links were resolved, not that the code has no consumers. DEV2 produced an empty impact list, which is retained in the examples.')
    p('Evaluate missed required callers and misleading links on multi-file edits. Existing language servers already offer incoming and outgoing call hierarchy APIs; integrating them is the stronger route to broader language and type support [2].', 'small')

    page('4 Test finder')
    p('<b>Useful for getting relevant feedback sooner.</b> Start from the function being changed and find test definitions that reference it directly, through a short call chain, or by a weaker name match. Give the agent the reason for each suggestion.')
    code('python nav.py --root example tests total --depth 4')
    heading('Actual candidates for total')
    story.append(table(['Test definition', 'Evidence', 'Distance'], [[x['name'], 'Static reference path', str(len(x['evidence']))] for x in shop_tests['items']], [238, 190, 76]))
    story.append(Spacer(1, 8))
    p('The example returns test_total, test_preview, and test_submit_order. These are different levels of the same pricing behavior. A test that mentions only the name is labeled text_match_only, so it is not confused with a resolved reference path.')
    heading('How to use a suggestion')
    code('python -m pytest --collect-only -q tests/test_checkout.py\npython -m pytest tests/test_checkout.py::test_total')
    p('The navigation tool itself neither imports tests nor invokes pytest. Candidate node IDs require collection checks, especially for inheritance and parameterization. When a class may only supply inherited tests, the tool proposes the file as the collection target and preserves the source definition for inspection [4].')
    heading('What the real examples revealed')
    p('The two toolz examples yielded resolved test-reference paths. The spooled-stream example returned 12 displayed matches, all lexical: the common name seek appears in tests for multiple classes. Those suggestions need review. This limitation is why the test finder ranks below source reading and mapping.')
    heading('Main risk and test')
    p('Fixtures, inherited methods, generated tests and runtime wiring can create links the index cannot see. Use these suggestions for an initial feedback loop and retain the normal regression suite. Evaluate whether important failing tests are found early and whether the extra query reduces total time to a correct patch.')

    page('5 Change batch planner')
    p('<b>The most direct grouping experiment, with the most uncertainty.</b> Given several requested edits, identify visible coordination needs and propose batches that can share supporting source.')
    heading('Two decisions are kept separate')
    p('First, requested definitions connected by reference paths, overlapping ranges, or shared named global writes stay in a coordination group. Second, the planner packs those groups into batches, preferring shared dependencies and files. It does not split a connected group merely to meet the requested batch size.')
    code('python nav.py --root example batch total checkout preview\npython nav.py --root example batch total validate_quantity')
    heading('Actual rolling window example')
    p('For the saved multi-function task, running_statistics references running_mean, running_min and running_max. The planner keeps all four requested changes in one coordination group. This makes the coupling visible while allowing supporting code to be read once.')
    story.append(table(['Static reading scenario', 'Selected source bytes'], [
        ['Read each requested dependency view separately', f"{batch['selected_source_bytes_read_separately']:,}"],
        ['Read the union of those source ranges once', f"{batch['selected_source_bytes_shared']:,}"],
    ], [367, 137]))
    story.append(Spacer(1, 8))
    p('These counts are computed from source ranges. They exclude imports, JSON metadata, model reasoning, edits, tests and retries. They do not measure actual reading behavior or token savings.', 'small')
    heading('How this differs from the earlier helper')
    p('The original grouping command suggested pairs without detected local dependency links. This new planner makes known coupling explicit before proposing shared-context batches. It is a separate implementation; the original pilot remains unchanged.')
    heading('Main risk and test')
    p('A missing graph edge does not prove independence, and edits in the same file can conflict. The planner performs no edits and launches no parallel work. Test actual adoption, coherent multi-function patches, rework, and total usage against Codex\'s existing ability to coordinate edits on its own.')

    page('Using the tools in a coding workflow')
    heading('One installation and five explicit questions')
    p('Unzip the portable toolkit and open a terminal in the folder containing nav.py. The included example can be explored immediately. For a coding episode, copy nav.py into an agent-accessible directory such as .code-nav and point --root at the target checkout. Python 3.11 or newer is sufficient; no service, model, or package installation is required.')
    code('python nav.py --root example map --query total\npython nav.py --root example context total\npython nav.py --root example impact total\npython nav.py --root example tests total\npython nav.py --root example batch total checkout preview')
    heading('The next agent comparison')
    p('Begin with a small usability check that observes whether the agent chooses the tool, receives a useful result, follows continuation fields, and continues editing normally. Record failures and skipped tool use. A forced-use run can diagnose the mechanism, but must be reported separately from optional adoption.')
    p('For an efficacy comparison, use fresh tasks with meaningful navigation work and compare ordinary Codex with one tool addition at a time. I would begin with separate context-reader and repository-map arms. Hold the model, task, environment, ordinary tools and grading contract fixed. Freeze the allocation and cost accounting before launching.')
    story.append(table(['Measure', 'Why it matters'], [
        ['Correct patches and regressions', 'Smaller context must still support the requested behavior.'],
        ['Actual tool use and useful outputs', 'Availability alone does not show that the mechanism was used.'],
        ['Whole-episode tokens and elapsed time', 'Count indexing, extra queries, rereads, failed attempts and repair work.'],
        ['Navigation errors and missed dependencies', 'Explain failures rather than hiding them in an average.'],
    ], [205, 299]))
    story.append(Spacer(1, 8))
    p('The five saved codebases are development material. They should not become the sole basis for a general benefit claim. No new agent cohort has been launched as part of this work.', 'small')

    page('Scope evidence and design precedents')
    heading('What is ready to use')
    p('All five commands are implemented in nav.py, with a CLI launcher, an authored example, integration instructions, focused tests, and saved outputs. The portable archive contains the runnable script and example. The repository retains the reproducible development runner and provenance records.')
    p('The focused suite checks aliases, re-exports, shadowing, ambiguity, conditional definitions, methods, source bindings, cycles, byte limits, pagination, stale source, test evidence and coordinated edits. The 30 CLI demonstrations verify command execution and response-size accounting. They do not test a model\'s coding performance.')
    heading('Current limits')
    p('This is a Python prototype. Every invocation reindexes its allowed files, so index time must be charged to the workflow. The default scan bound is 2,000 Python files, 2 MB per file and 50 MB in total. Skipped files and limits are disclosed. Git-aware enumeration uses tracked and nonignored files; filesystem fallback uses explicit default exclusions. These controls are not an operating-system sandbox.')
    p('We have not established novelty, optimal retrieval, complete dependency resolution, or a practical improvement over Codex. Semantic search, persistent navigation memory, and automatic parallel editing remain outside this prototype. They add relevance, staleness, or coordination problems that should be justified by a concrete failure first.')
    heading('Existing approaches worth building on')
    sources = [
        ('1 Aider repository map', 'https://aider.chat/docs/repomap.html', 'Selected repository signatures and graph-based context ranking. This is an established design precedent.'),
        ('2 Microsoft Language Server Protocol call hierarchy', 'https://github.com/microsoft/language-server-protocol/blob/gh-pages/_specifications/lsp/3.17/language/callHierarchy.md', 'Definitions for preparing a hierarchy and querying incoming and outgoing calls.'),
        ('3 Python ast documentation', 'https://docs.python.org/3/library/ast.html', 'Source parsing and node grammar. Parsing alone does not resolve all runtime behavior.'),
        ('4 pytest invocation guide', 'https://docs.pytest.org/en/stable/how-to/usage.html', 'Selecting tests by collection arguments and examining collection output.'),
    ]
    for title, url, description in sources:
        p(f'<link href="{escape(url)}" color="#24566E"><b>{escape(title)}</b></link><br/>{escape(description)}', 'small')
    p('Primary documentation was reviewed on November 5, 2026. Local evidence is saved under experiments/dependency_memory/results/code_navigation_2026-11-05. The earlier optional-tool pilot is retained separately under codex_workflow_dev_2026-11-05.', 'small')

    output = OUT / 'Five Code Navigation Tools.pdf'
    doc = SimpleDocTemplate(str(output), pagesize=(612, 792), leftMargin=54, rightMargin=54,
                            topMargin=48, bottomMargin=50, title='Five tools for navigating Python codebases',
                            author='ContextResearch', subject='Working prototypes and evaluation priorities')
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    zip_path = OUT / 'Code Navigation Toolkit.zip'
    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for name in ('nav.py', 'CODEX_USAGE.md'):
            z.write(PACKAGE / name, name)
        for file in sorted((PACKAGE / 'example').rglob('*.py')):
            z.write(file, file.relative_to(PACKAGE).as_posix())
        z.writestr('README.txt', 'Code navigation toolkit\n\nPython 3.11+; standard library only.\n\nOpen a terminal in this folder and run:\npython nav.py --root example map --query total\npython nav.py --root example context total\npython nav.py --root example impact total\npython nav.py --root example tests total\npython nav.py --root example batch total checkout preview\n\nFor your own Python repository, replace example with its path.\nNo network or model calls. Read-only static candidates, not complete runtime analysis.\n')
        z.writestr('manifest.json', json.dumps({'version': 'code-navigation-v1', 'nav_sha256': report['source_sha256']['nav.py'], 'model_evaluation': 'not performed'}, indent=2))
    reader = PdfReader(output)
    assert len(reader.pages) == 8, f'Unexpected pagination: {len(reader.pages)}'
    for page in reader.pages:
        assert len(page.extract_text()) > 300
    print(json.dumps({'pdf': str(output), 'pages': len(reader.pages), 'toolkit': str(zip_path)}, indent=2))


CASE_ORDER = ['dev1', 'dev2', 'dev3', 'dev4', 'dev5']

if __name__ == '__main__':
    main()
