"""Build the audited v2 findings document from saved measurements only."""
import json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Flowable

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/'experiments/dependency_memory/results/context_controller_v2_2026-11-06'
OUTPUT=ROOT/'build/context-controller-v2/Fine Source Views Findings.pdf'
INK=colors.HexColor('#173248');TEAL=colors.HexColor('#087f8c');GRAY=colors.HexColor('#607080')
PALE=colors.HexColor('#eef4f6');RED=colors.HexColor('#b55848')
LABELS={'new1':'Mixed Windows separators','new2':'Empty platform iterables',
        'new3':'Empty arbitrary versions','new4':'Cached recurrence copying',
        'new5':'Leap-year day 366','new6':'Async generator exceptions',
        'new7':'Weekday file rotation','new8':'Out-of-range timestamps'}


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def number(value):return f'{value:,}'
def pct(ratio):return f'{(ratio-1)*100:+.1f}%'


class TaskRatios(Flowable):
    def __init__(self,rows):
        super().__init__();self.rows=rows;self.width=508;self.height=204
    def draw(self):
        c=self.canv;left=165;plot=270;upper=max([1.5]+[r['token_ratio']*1.15 for r in self.rows if r['token_ratio'] is not None])
        for tick in (0,.5,1,1.5,2,2.5,3,4,5):
            if tick>upper:continue
            x=left+plot*tick/upper;c.setStrokeColor(colors.HexColor('#cbd7df'));c.line(x,18,x,198)
            c.setFillColor(GRAY);c.setFont('Helvetica',8);c.drawCentredString(x,5,f'{tick:g}x')
        c.setStrokeColor(INK);c.setLineWidth(1.1);x=left+plot/upper;c.line(x,18,x,198)
        for i,row in enumerate(self.rows):
            y=190-i*23;c.setFont('Helvetica',8.6);c.setFillColor(INK)
            c.drawString(0,y-3,LABELS[row['task_id']])
            if row['token_ratio'] is None:
                c.setFillColor(GRAY);c.drawString(left+5,y-3,'usage missing');continue
            c.setFillColor(RED if row['quality_success']<row['reader_success'] else TEAL)
            width=plot*row['token_ratio']/upper;c.rect(left,y-4,width,8,stroke=0,fill=1)
            c.setFont('Helvetica',8);c.drawString(left+plot+8,y-3,f"{row['token_ratio']:.2f}x")


def build():
    report=read(RUN/'report.json');audit=read(RUN/'replay_audit.json')
    accounting=read(RUN/'accounting_audit.json');mechanisms=read(RUN/'mechanisms.json')
    manifest=read(RUN/'manifest.json');choice=read(RUN/'choice_replay.json')
    auto=read(RUN/'auto_view_diagnostic.json');sensitivity=read(RUN/'message_sensitivity/report.json')
    if not accounting['allocation_closed'] or not audit['patch_replay_passed'] or not accounting['data_integrity_passed']:
        raise ValueError('All terminal records, matching patch replay and data integrity required; accounting gaps stay visible')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='LeadV2',fontName='Helvetica',fontSize=12,leading=17,textColor=INK,spaceAfter=12))
    styles.add(ParagraphStyle(name='SmallV2',fontName='Helvetica',fontSize=8.2,leading=11.5,textColor=GRAY,spaceAfter=8))
    styles.add(ParagraphStyle(name='CellV2',fontName='Helvetica',fontSize=8.2,leading=10.5,textColor=INK))
    styles['Title'].fontName='Helvetica-Bold';styles['Title'].fontSize=25;styles['Title'].leading=29;styles['Title'].textColor=INK
    styles['BodyText'].fontSize=10;styles['BodyText'].leading=14;styles['BodyText'].textColor=INK;styles['BodyText'].spaceAfter=9
    styles['Heading2'].fontSize=14;styles['Heading2'].textColor=INK;styles['Heading2'].spaceAfter=8
    def p(text,style='BodyText'):return Paragraph(text,styles[style])
    def table(rows,widths,padding=7):
        cells=[[p(escape(str(value)),'CellV2') for value in row] for row in rows]
        result=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
        result.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),PALE),('VALIGN',(0,0),(-1,-1),'TOP'),
            ('TOPPADDING',(0,0),(-1,-1),padding),('BOTTOMPADDING',(0,0),(-1,-1),padding),
            ('LINEBELOW',(0,0),(-1,0),.8,colors.HexColor('#a8bdc7')),
            ('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#d9e2e7'))]))
        return result
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor('#d9e2e7'));canvas.line(52,42,560,42)
        canvas.setFont('Helvetica',8);canvas.setFillColor(GRAY)
        canvas.drawString(52,29,'ContextResearch | Fine source views | November 6, 2026')
        canvas.drawRightString(560,29,str(doc.page))
    arms=report['arms'];contrast=report['contrast'];gate=report['practical_gate']
    headline='The numerical gain gate was met' if gate['met'] else 'The practical-gain gate was not met'
    quality_mechanisms=mechanisms['arms']['quality']
    all_full=(quality_mechanisms['successful_reads']>0 and
              quality_mechanisms['view_counts'].get('explicit_full',0)==quality_mechanisms['successful_reads'])
    if all_full:headline='The agent bypassed the new selector'
    lead=f"Saved controller patches pass {arms['quality']['graded_success']}/16 trusted suites; current-reader patches pass {arms['reader']['graded_success']}/16. "
    if report['complete']:
        lead+=f"The revised arm uses {pct(contrast['pooled_token_ratio'])} reported tokens and {pct(contrast['pooled_time_ratio'])} coding time."
    else:
        lead+='A timed-out episode has no terminal usage record. Total token savings cannot be assessed.'
    story=[p('Fine source views: fresh-task findings','Title'),p(headline,'LeadV2'),
           p('Eight new historical Python bugs, four repositories, two policies and two repetitions per task: 32 admitted native coding episodes. The controller and its quality proxy were frozen before task intake.'),p(lead,'LeadV2')]
    rows=[['Policy','Patch suites','Observed tokens','Uncached + output','Coding minutes']]
    for arm,label in (('reader','Current reader'),('quality','Quality controller')):
        a=arms[arm];rows.append([label,f"{a['graded_success']}/16",number(a['total_tokens']),number(a['uncached_input_plus_output']),f"{a['observed_wall_seconds']/60:.2f}"])
    story.extend([table(rows,[116,66,108,113,105]),Spacer(1,10)])
    if not report['complete']:
        story.append(p(f"Usage coverage: reader {arms['reader']['usage_observed']}/16; controller {arms['quality']['usage_observed']}/16. These are observed subtotals, not complete costs. Completed-and-passing runs: reader {mechanisms['arms']['reader']['completed_and_passed']}/16; controller {mechanisms['arms']['quality']['completed_and_passed']}/16.",'SmallV2'))
    if all_full:
        story.append(p('Every successful read in the revised arm explicitly requested full source, using the same operation as the baseline. The observed totals do not establish a benefit from the new quality objective.'))
    story.extend([p('What counts as a practical gain','Heading2'),
        p('<b>Efficiency route:</b> at least 15% fewer reported tokens, no task losing a passing repair, and no more than 10% added time. <b>Quality route:</b> at least two additional passing episodes, no more than 10% added tokens or time, and no task falling from reader 2/2 to controller 0/2.'),
        p((f"Efficiency route: {'met' if gate['efficiency_path'] else 'not met'}. Quality route: {'met' if gate['quality_path'] else 'not met'}." if report['complete'] else 'Neither route is eligible: complete accounting is required.')+' Thresholds were fixed before coding admissions.'),
        p('This is a selected development comparison across eight task clusters. Two trajectories per policy do not turn it into sixteen independent tasks. Passing the gate would justify broader prospective testing, not a deployment or population claim.','SmallV2'),
        p('Cached input is included once. Uncached input plus output is not a subscription-price formula. Server revision, sampling seed and subscription debit were unavailable.','SmallV2'),PageBreak()])
    story.extend([p('What changed in the tool','Title'),
        p('The controller chooses how much exact source to show. It does not predict or generate the repair.','LeadV2'),
        table([['Change','Purpose'],['Signature, outline, focus and full-body views','Make useful pieces of a large definition available within the byte budget.'],
               ['Weighted omitted-evidence score','Prefer retaining interfaces, guards, state updates, returns, exceptions and public assertions.'],
               ['Caller, callee and public-test support','Include related behavioral evidence and complementary interface endpoints.'],
               ['Previously emitted source ranges','Avoid paying again for unchanged source already returned by the helper; invalidate changed files.']], [177,331]),
        Spacer(1,12),p('The frozen selection objective','Heading2'),
        p('<b>Serialized packet bytes + estimated later-read bytes + 1800 x omitted evidence</b>'),
        p('The evidence term is an uncalibrated engineering proxy for repair quality. Its weights are not probabilities of correctness. An 80-state beam searches up to eight support definitions plus the requested roots; it is approximate and has no global optimality claim.'),
        p('The baseline keeps the original depth-one/limit-twelve default read. Both arms share the 12,000-byte default, robust arguments, explicit full-body reads, continuation, ordinary file access, editing and tests. Both must make an initial helper read before editing production code; later helper use is discretionary.'),
        p('This compares the combined changes in view granularity, serialization, quality scoring and helper-range history. It does not identify the causal contribution of any one component. Prior output is a declared information channel; it does not prove model retention or irreversible memory.','SmallV2'),PageBreak()])
    story.extend([p('Results on each fresh task','Title'),p('Reported-token ratios aggregate both repetitions where usage is known. The line is 1.0x; red marks fewer controller patch passes. These descriptive ratios span an infrastructure correction.','SmallV2'),TaskRatios(report['tasks']),Spacer(1,10)])
    rows=[['Task','Reader passes','Controller passes','Token ratio','Time ratio']]
    for row in report['tasks']:
        rows.append([LABELS[row['task_id']],f"{row['reader_success']}/2",f"{row['quality_success']}/2",
                     f"{row['token_ratio']:.2f}x" if row['token_ratio'] is not None else 'Usage gap',
                     f"{row['time_ratio']:.2f}x" if row['time_ratio'] is not None else 'Not reported'])
    median_text=(f"Median task token ratio: {contrast['median_task_token_ratio']:.2f}x. Median task time ratio: {contrast['median_task_time_ratio']:.2f}x." if report['complete'] else 'The frozen completeness rule suppresses full-allocation contrasts and the interrupted task\'s ratios, including its known wall time. No missing usage is filled with zero.')
    story.extend([table(rows,[190,78,90,75,75],padding=5),Spacer(1,10),
        p(median_text+' All individual episodes are listed on the final page.','SmallV2'),
        p('Tasks come from packaging, dateutil, loguru and itsdangerous, all unused by the earlier native cohorts. Each upstream reference changes one production file. Public historical tasks may occur in model pretraining; the cohort does not establish generalization to large multi-file work.','SmallV2'),PageBreak()])
    story.extend([p('What the agent actually used','Title')])
    rows=[['Measurement','Current reader','Quality controller']]
    measures=[('Successful source reads','successful_reads'),('Read packet bytes','read_packet_bytes'),
              ('Source text bytes in reads','read_source_bytes'),('Reads with earlier helper ranges available','source_state_used'),
              ('File-state invalidations','invalidated_files'),('Nonzero reader shell commands','unsuccessful_reader_shell_commands')]
    for label,key in measures:rows.append([label]+[number(mechanisms['arms'][a][key]) for a in ('reader','quality')])
    story.extend([table(rows,[280,114,114]),Spacer(1,12),
        p((f"All {quality_mechanisms['successful_reads']} reads in the revised arm explicitly request full source. " if all_full else f"The saved read modes are {escape(str(quality_mechanisms['view_counts']))}. ")+f"It automatically selects {quality_mechanisms['selected_public_tests']} public-test views. These are observed tool behaviors, not a causal explanation of repair outcomes."),
        p('Full-source overrides skip the optimizer; those calls therefore do not test the quality objective. They still obey the byte cap and may be truncated.'),
        p(f"Offline replay reconstructs {choice['eligible']}/32 initial requests exactly. Removing the quality weight changes selected source on {choice['quality_changes_source_vs_cost']} of those actual requests. Replay checks the selected source and packet; it does not run a counterfactual model trajectory."),
        p('One later baseline read had prior helper ranges available, but the baseline path does not use them for selection. The new history-aware selection mechanism therefore also lacks live exposure. All initial reads precede observed production edits.','SmallV2'),PageBreak()])
    story.extend([p('Offline diagnostics','Title'),
        p('These source outputs were never shown to the coding agents. They do not establish repair quality, model-token savings or faster work.','LeadV2'),
        p(f"Changing only the detail option to auto on {auto['eligible']} reconstructed requests changes quality-versus-cost source selection on {auto['quality_changes_source_vs_cost']} requests. The original source, roots, questions, budget, prior helper ranges and response metadata are retained. All outputs match literal source and fit their budgets.")])
    rows=[['Forced-auto policy','Packet bytes, summed','Source text bytes, summed']]
    for mode,label in (('reader','Current reader'),('quality','Quality objective'),('cost','Cost-only objective')):
        eligible=[r for r in auto['records'] if r['eligible']]
        rows.append([label,number(sum(r['views'][mode]['response_bytes'] for r in eligible)),
                     number(sum(r['views'][mode]['source_bytes'] for r in eligible))])
    story.extend([table(rows,[188,160,160]),Spacer(1,10),
        p('The rows sum the same 32 requests, including repeated tasks. Bytes are not model tokens or money. Smaller cost-only outputs are not evidence of equally good repairs.','SmallV2'),
        p(f"The quality rule selects {auto['quality_view_types']['full']} full, {auto['quality_view_types']['focus']} focus, {auto['quality_view_types']['outline']} outline and {auto['quality_view_types']['signature']} signature views, with {auto['quality_deferred_candidates']} candidates deferred. The weights remain an uncalibrated proxy."),
        p('Task-contract sensitivity','Heading2'),
        p(f"On the timestamp task, a post hoc alternative test replaces the literal message-word check with the prompt's payload requirement, retaining exception type, date and all other tests. The original base still fails and the reference repair passes. It changes {len(sensitivity['changed_outcomes'])}/4 episode outcomes. The original primary scores and gain gate remain unchanged."),
        p('Both second-pass recurrence-copy patches fail 28 checks requiring an empty restored cache. The prompt does not explicitly require that internal reset. The strict failures remain; passing other cases does not prove complete functional correctness. No alternative regrade was performed for this task.','SmallV2'),PageBreak()])
    story.extend([p('Verification and scope','Title'),
        p('Independent grading','Heading2'),
        p(f"All {audit['episode_count']} production patches were independently replayed. The replay contains {number(sum(r['replay_case_count'] for r in audit['records']))} individual case outcomes. Actor test and configuration changes cannot weaken the grade: patches are applied to pristine source with trusted public and frozen upstream regression tests."),
        p('Before admission, each original public suite passed, its augmented suite failed on the original source, and the upstream production repair passed that same augmented suite. Parameterized-case renumbering is explicitly verified, and initial dependency/setup failures remain recorded.'),
        p('A retained infrastructure failure','Heading2'),
        p('After nine admissions, a test-runner bug was corrected: Windows worker processes could reenter pytest because the wrapper lacked a main guard. Local original/corrected controls verify the fix, including loguru\'s public multiprocessing module. The correction applies only to the 23 unstarted identities; controller, prompts, budgets and grading remain frozen.'),
        p('The original rotation-reader episode timed out at 600 seconds with no terminal usage, although its saved patch passes trusted tests. It was not rerun. The accounting audit therefore remains incomplete; passing data-integrity and patch-replay checks do not erase that gap or the change in infrastructure.','SmallV2'),
        p('Environment and scope','Heading2'),
        p('Native GPT-5.6 Luna at low effort, Windows, Python 3.12.4, one worker, fresh ephemeral sessions and a 600-second episode limit. Network and external agent tools are disabled. Concrete sandbox probes check evaluator denial and target-project source origins; they do not prove universal OS isolation. Git ownership failures and dependency-ACL corrections are documented.','SmallV2'),
        p('Grading uses the complete declared tests directory, with stress exclusions and packaging opt-in property tests excluded; upstream platform and optional skips remain. Coding time excludes checkout preparation and independent grading/replay. Two infrastructure smokes are separate from the 32 episodes.','SmallV2'),PageBreak()])
    story.extend([p('Every coding episode','Title'),p('R = current reader; Q = quality controller. PASS* is a passing saved patch from an interrupted coding run. Unknown usage is retained. Time includes the actor\'s tests.','SmallV2')])
    rows=[['Task / run / policy','Trusted suite','Reported tokens','Uncached + output','Seconds','Reads']]
    for row in sorted(report['records'],key=lambda r:(r['task_id'],r['repeat'],r['arm'])):
        status=('PASS' if row['success'] else 'FAIL')+('*' if row['disposition']!='known' else '')
        rows.append([f"{row['task_id']} / {row['repeat']} / {'R' if row['arm']=='reader' else 'Q'}",status,
                     number(row['usage']['total_tokens']) if row.get('usage') else 'Unknown',
                     number(row['usage']['uncached_input_plus_output']) if row.get('usage') else 'Unknown',f"{row['wall_seconds']:.1f}",row['reader_calls']])
    story.extend([table(rows,[125,70,100,111,60,42],padding=3),Spacer(1,10),
        p('Primary records: experiments/dependency_memory/results/context_controller_v2_2026-11-06/. Source commits and upstream PR links are in manifest.json; the frozen protocol, objective and environment notes are in the context_controller_v2 package.','SmallV2')])
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    SimpleDocTemplate(str(OUTPUT),pagesize=(612,792),leftMargin=52,rightMargin=52,topMargin=48,bottomMargin=58,
                      title='Fine source views: fresh-task findings',author='ContextResearch').build(story,onFirstPage=footer,onLaterPages=footer)
    print(OUTPUT)


if __name__=='__main__':build()
