"""Build the one-page research decision from the charged turns and independent replay."""
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas
from .data import OUT,ROOT,read


def main():
    accounting=read(OUT/'accounting.json'); freeze=read(OUT/'retry/freeze.json')
    replay=read(OUT/'retry/standard-replay.json'); routing={}
    for gate in ('exact','valid'):
        rows=[r for r in freeze['schedule'] if r['policy']==gate]
        correct=0;again=0
        for r in rows:
            task=replay[r['task']]
            counts=task['counts'][r['id']]
            correct+=all(set(c)<={'exact','valid alternative'} for c in counts.values())
            allowed={'exact','valid alternative'} if gate=='valid' else {'exact'}
            again+=any(task['fixture_outputs'][str(i)][r['id']]['grade'] not in allowed
                       for i in freeze['tasks'][r['task']]['witness_ids'])
        routing[gate]=(sum(r['route'] for r in rows if r['incumbent']=='alternative'),
                       sum(r['route'] for r in rows if r['incumbent']=='original'),correct,again)
    cost=accounting['native']['redundant']
    out=ROOT/'output/pdf/agent-retry-decisions-2026-11-26.pdf'
    c=Canvas(str(out),pagesize=letter,invariant=1,pageCompression=1)
    c.setTitle('When should an agent try again?');c.setAuthor('ContextResearch')
    ink,teal,mute,rule,pale=[HexColor(s) for s in ('#162E32','#00685B','#43575A','#C2CFCC','#EAF2ED')]
    left,right=42,570
    def text(x,y,s,size=11,font='Helvetica',color=ink,align='left'):
        c.setFont(font,size);c.setFillColor(color)
        {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,str(s))
    def para(y,s,size=11,leading=15):
        for line in simpleSplit(s,'Helvetica',size,right-left):
            text(left,y,line,size);y-=leading
        return y
    def line(y):
        c.setStrokeColor(rule);c.setLineWidth(.65);c.line(left,y,right,y)
    text(left,752,'ContextResearch',12,'Helvetica-Bold',teal)
    text(right,752,'Agent design  /  26 November 2026',10,color=mute,align='right');line(738)
    text(left,699,'When should an agent try again?',31,'Times-Bold')
    y=para(671,'Before a failed check can spend another model call, try a second answer that the specification permits. Our grader sent a correct patch back because it returned a different longest common subsequence.',12.5,17)
    y-=17;text(left,y,'Two tasks, four starting patches, one retry allowed',17,'Times-Bold');y-=47
    c.setFillColor(pale);c.roundRect(left,y-8,right-left,36,3,stroke=0,fill=1)
    text(left+8,y+4,'Retry rule',10,'Helvetica-Bold',teal)
    for x,h1,h2 in [(249,'Valid patches','sent back'),(342,'Genuine bugs','sent back'),(434,'Final patches','valid'),(524,'Would retry','again')]:
        text(x,y+11,h1,9.7,'Helvetica-Bold',teal,'center');text(x,y-1,h2,9.7,'Helvetica-Bold',teal,'center')
    for key,label in [('exact','Match one answer'),('valid','Check the contract')]:
        y-=28;text(left+8,y,label,11,'Helvetica-Bold')
        for x,v,den in zip((249,342,434,524),routing[key],(2,2,4,4)):text(x,y,f'{v}/{den}',12,align='center')
        line(y-9)
    y-=30
    y=para(y,f"The two calls on already-valid patches took {cost['summed_episode_seconds']:.2f} summed editor-seconds and {cost['tokens']['totalTokens']:,} reported tokens. Both rules repaired both genuine defects. The final column rechecks the returned patches. No second retry was issued.",10.8,14.8)
    y-=5;y=para(y,'The string alternative came from a fresh editor. The graph alternative came from reversing the input order of a known-good sorter. All final patches satisfied the property on all 10 string examples or all 3 original graph fixtures as well as their finite test domains.',10.8,14.8)
    y-=17;text(left,y,'How to expose the mistake',17,'Times-Bold');y-=23
    y=para(y,'For the strings TATAGC and TAGCAG, both TAGC and TAAG are optimal. Swapping the input strings made a known-good reference return a different valid answer on 1,028 of 3,969 small input pairs. Reversing input vertex order exposed the same problem on 227 of 543 four-vertex DAGs. It missed 124 other ambiguous graphs.',10.8,14.8)
    y-=18;text(left,y,'What happened to the branch-search idea?',17,'Times-Bold');y-=22
    y=para(y,'Across 14 programs, coverage and branch forcing ruled out 32 of 152 condition mutations. Checking operand conflicts added zero. Only one of 16 fresh editors changed just a condition, and that patch passed. Checking all 16 against the corrected task grades left no failing proposal for a branch filter to catch.',10.8,14.8)
    y-=18;text(left,y,'Before enabling automatic retries',17,'Times-Bold');y-=22
    y=para(y,'Put a second known-valid output and a near-miss defect into tests for the checker itself. Then replay real retry decisions and charge the calls they would change. These two tasks were chosen for ambiguity. The frequency and savings in production remain open.',10.8,14.8)
    if y<54: raise ValueError('Report overlaps footer')
    line(45);text(left,29,'16 first editors, 6 follow-up turns and 1 transport calibration. All follow-up patches independently replayed.',8.5,color=mute)
    text(right,29,'1 / 1',8.5,color=mute,align='right');c.save()
    print(out)


if __name__=='__main__': main()
