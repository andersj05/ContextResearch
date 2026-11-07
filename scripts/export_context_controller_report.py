"""Render the completed, audited fresh-task comparison as a compact PDF."""
import json
from pathlib import Path
import sys
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Flowable

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/'experiments/dependency_memory/results/context_controller_2026-11-06'
OUTPUT=ROOT/'build/context-controller/Fresh Coding Task Findings.pdf'
INK=colors.HexColor('#173248');TEAL=colors.HexColor('#087f8c');BLUE=colors.HexColor('#5278ac')
GRAY=colors.HexColor('#607080');PALE=colors.HexColor('#eef4f6')
NAMES={'reader':'Current reader','batch':'Fixed batch','adaptive':'Adaptive'}
LABELS={'fresh1':'Cache replacement eviction','fresh2':'Cached method class access','fresh3':'Qualified SQL names',
        'fresh4':'SQL window functions','fresh5':'Directory entry matching','fresh6':'Failed backend rebuild',
        'fresh7':'Environment-variable hints','fresh8':'Sentinel copy and pickle'}


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def number(n):return f'{n:,}'
def pct(r):return f'{(r-1)*100:+.1f}%'


class Ratios(Flowable):
    def __init__(self,pairs,width=470,height=190):
        Flowable.__init__(self);self.pairs=pairs;self.width=width;self.height=height
    def draw(self):
        c=self.canv;left=150;plot=260;top=175
        upper=max(1.5,max(p['token_ratio'] for p in self.pairs)*1.13)
        c.setStrokeColor(colors.HexColor('#c8d4db'))
        for tick in (0,0.5,1.0,1.5,2.0,2.5,3.0):
            if tick>upper:continue
            x=left+plot*tick/upper;c.line(x,12,x,top+4)
            c.setFillColor(GRAY);c.setFont('Helvetica',8);c.drawCentredString(x,1,f'{tick:g}x')
        c.setStrokeColor(INK);c.setLineWidth(1.2);x=left+plot/upper;c.line(x,12,x,top+4)
        for i,p in enumerate(self.pairs):
            y=top-i*21;c.setFillColor(INK);c.setFont('Helvetica',8.5)
            c.drawString(0,y-3,LABELS[p['task_id']])
            r=p['token_ratio'];c.setFillColor(TEAL if p['treatment_success'] else colors.HexColor('#b55848'))
            c.rect(left,y-4,plot*r/upper,8,fill=1,stroke=0)
            c.setFont('Helvetica',8);c.drawString(left+plot*r/upper+5,y-3,f'{r:.2f}x')


def build():
    report=read(RUN/'report.json');audit=read(RUN/'replay_audit.json');manifest=read(RUN/'manifest.json')
    mechanisms=read(RUN/'mechanisms.json')
    if not report['complete'] or not audit['passed'] or not audit['replayed']:
        raise ValueError('Complete comparison and passing independent replay required')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Lead',fontName='Helvetica',fontSize=12,leading=17,textColor=INK,spaceAfter=13))
    styles.add(ParagraphStyle(name='SmallText',fontName='Helvetica',fontSize=8.5,leading=12,textColor=GRAY,spaceAfter=8))
    styles.add(ParagraphStyle(name='CellText',fontName='Helvetica',fontSize=8,leading=10,textColor=INK))
    styles['Title'].fontName='Helvetica-Bold';styles['Title'].fontSize=25;styles['Title'].leading=29;styles['Title'].textColor=INK
    styles['BodyText'].fontName='Helvetica';styles['BodyText'].fontSize=10;styles['BodyText'].leading=14;styles['BodyText'].textColor=INK;styles['BodyText'].spaceAfter=9
    styles['Heading2'].textColor=INK;styles['Heading2'].fontSize=14;styles['Heading2'].spaceAfter=9
    def p(text,style='BodyText'):return Paragraph(text,styles[style])
    def table(rows,widths):
        values=[[p(escape(str(x)),'CellText') for x in row] for row in rows]
        t=Table(values,colWidths=widths,repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),PALE),('VALIGN',(0,0),(-1,-1),'TOP'),
          ('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),
          ('LINEBELOW',(0,0),(-1,0),0.8,colors.HexColor('#a8bdc7')),
          ('LINEBELOW',(0,1),(-1,-1),0.3,colors.HexColor('#d9e2e7'))]))
        return t
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor('#d9e2e7'));canvas.line(52,42,560,42)
        canvas.setFont('Helvetica',8);canvas.setFillColor(GRAY)
        canvas.drawString(52,29,'ContextResearch | Native Codex development comparison | November 6, 2026')
        canvas.drawRightString(560,29,str(doc.page))
    arms=report['arms'];contrast=report['contrasts_with_reader']['adaptive']
    story=[p('Fresh coding tasks: no adaptive gain','Title'),
      p('Eight historical bugs. Four repositories. Three reader policies. Twenty-four native Codex episodes.','Lead'),
      p('Each task was attempted once per policy using GPT-5.6 Luna with low reasoning effort. All arms received the same task prompt and a required initial source read, with ordinary search, editing and tests still available.'),
      p(f"Adaptive passed trusted tests on {arms['adaptive']['graded_success']}/8 tasks versus {arms['reader']['graded_success']}/8 for the current reader. It used {pct(contrast['pooled_token_ratio'])} total reported tokens and {pct(contrast['pooled_time_ratio'])} agent time. All unsuccessful repairs remain in these totals.",'Lead')]
    rows=[['Policy','Trusted suites','Reported tokens','Uncached + output','Agent minutes']]
    for arm in ('reader','batch','adaptive'):
        a=arms[arm];rows.append([NAMES[arm],str(a['graded_success'])+'/8',number(a['total_tokens']),number(a['uncached_input_plus_output']),f"{a['observed_wall_seconds']/60:.2f}"])
    story += [table(rows,[110,65,112,112,71]),Spacer(1,15),p('How to read the comparison','Heading2'),
      p('The current reader returns the requested definition and its direct static dependencies. Fixed batching takes the largest fitting bundle from a bounded candidate set. The adaptive controller chooses a subset using an uncalibrated estimate of future reads and a declared call-overhead price.'),
      p('The secondary uncached-input-plus-output counter is 14.3% lower for adaptive. That does not establish a cheaper correct repair or subscription-dollar savings. One realization per selected task does not establish a statistically confirmed effect. The current reader remains the recommended comparison default.'),
      p('Reported input-plus-output tokens include cached input. Cache and reasoning counters are subsets and are not added twice. Actual subscription charges and the server model revision were unavailable. Independent evaluator time is reported separately in the saved grades.','SmallText'),PageBreak()]
    story += [p('Every task and outcome','Title'),p('Adaptive reported-token ratio to the current reader. The vertical reference line is 1.0x. Red marks an adaptive repair that failed the trusted suite.','SmallText'),Ratios(contrast['pairs']),Spacer(1,13)]
    rows=[['Task','Current reader','Fixed batch','Adaptive']]
    lookup={(r['task_id'],r['arm']):r for r in report['records']}
    for task in manifest['tasks']:
        cells=[LABELS[task['id']]]
        for arm in ('reader','batch','adaptive'):
            r=lookup[(task['id'],arm)];cells.append(('PASS' if r['success'] else 'FAIL')+' | '+number(r['usage']['total_tokens'])+' tokens')
        rows.append(cells)
    story += [table(rows,[153,106,106,105]),Spacer(1,12),p('All eight base suites passed before evaluation; the added regressions failed on the original source and passed with the upstream repair. Candidate production changes were applied to pristine checkouts and independently replayed against trusted tests. Agent test or configuration edits cannot weaken that evaluator.','SmallText'),PageBreak()]
    story += [p('What the tools actually did','Title'),p('Smaller tool outputs and cheaper complete coding episodes are separate measurements.','Lead')]
    rows=[['Measurement','Current reader','Fixed batch','Adaptive']]
    fields=[('Successful read calls','reader_calls'),('Valid helper response bytes','tool_response_bytes'),('Reader internal seconds','tool_seconds')]
    for label,key in fields:
        rows.append([label]+[f"{arms[a][key]:.2f}" if key=='tool_seconds' else number(arms[a][key]) for a in ('reader','batch','adaptive')])
    for view in ('narrow','batch'):
        rows.append([view.capitalize()+' read views']+[arms[a]['read_views'][view] for a in ('reader','batch','adaptive')])
    m=mechanisms['matched_request_replay'];errors=mechanisms['unsuccessful_reader_command_kinds']
    story += [table(rows,[182,96,96,96]),Spacer(1,13),p('Three practical lessons','Heading2'),
      p(f"<b>The menu constrained the choice.</b> All three narrow adaptive views were forced: one had no candidates and two had no fitting support. Fixed-request replay reproduces all 24 actual packets and gives identical fixed/adaptive source on {m['identical_batch_and_adaptive']}/24 requests. Only {m['adaptive_requests_different_from_fixed_batch']}/8 actual adaptive requests differ from fixed batching."),
      p(f"<b>Usability cost real work.</b> There were {sum(errors.values())} failed helper commands, including {errors['byte_option_position']} option-position errors. A separate adapter now accepts either option order and passes four offline checks. It was not used in the study and has no measured live-agent gain."),
      p('<b>Optimize for correct repairs.</b> The next version should use smaller source units, relevant public contracts/tests, prior-read information and a correctness-aware cost model. Every episode had only one successful read, so repeated adaptation and optional adoption remain untested.'),
      p('Verification and scope','Heading2'),
      p('All 24 production patches replay with identical outcomes across 18,678 trusted test cases. This selected four-repository Python cohort uses a Windows study environment: 14 actor Git inspections failed, filesystem enumeration was used, and standard stress exclusions and optional-backend/platform skips remain recorded. New to this project does not mean absent from model pretraining.','SmallText'),
      p('Packet hashes verify captured CLI output, not exact model-side retention. Valid helper bytes exclude failed-command output; episode totals retain its cost. Internal reader time excludes launcher startup. The separate 39,860-token infrastructure smoke is outside the coding comparison. Full methods, failures and audit records are in the study directory.','SmallText'),
      p('experiments/dependency_memory/results/context_controller_2026-11-06/','SmallText')]
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    SimpleDocTemplate(str(OUTPUT),pagesize=(612,792),rightMargin=52,leftMargin=52,topMargin=48,bottomMargin=58,
      title='Fresh coding task findings',author='ContextResearch').build(story,onFirstPage=footer,onLaterPages=footer)
    print(OUTPUT)


if __name__=='__main__':build()
