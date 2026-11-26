"""Generate a single-page decision brief directly from the saved measurements."""
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas
from .common import OUT,ROOT,read


def main():
    acc=read(OUT/'accounting.json');w=read(OUT/'witness-results.json')['summary']
    reviews=read(OUT/'review-replay.json')['results'];selector=read(OUT/'next-check.json.gz')['all']['summary']
    output=ROOT/'output/pdf/agent-check-selection-2026-11-26.pdf'
    c=Canvas(str(output),pagesize=letter,invariant=1,pageCompression=1)
    c.setTitle('Which check should earn another editor turn?');c.setAuthor('ContextResearch')
    ink,teal,mute,rule,pale=[HexColor(s) for s in ('#152C32','#00685B','#41585D','#BBCBC8','#E9F2EE')]
    left,right=39,573
    def text(x,y,v,size=10,font='Helvetica',color=ink,align='left'):
        c.setFillColor(color);c.setFont(font,size)
        {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,str(v))
    def line(y):
        c.setStrokeColor(rule);c.setLineWidth(.6);c.line(left,y,right,y)
    def para(y,s,size=10.5,leading=14):
        for ln in simpleSplit(s,'Helvetica',size,right-left):
            text(left,y,ln,size);y-=leading
        return y
    text(left,755,'ContextResearch',11,'Helvetica-Bold',teal);text(right,755,'Agent design  /  26 November 2026',9,color=mute,align='right');line(744)
    text(left,708,'Which check should earn another editor turn?',25,'Times-Bold')
    y=para(685,'For recurring work, save a test that caught an earlier public-passing patch. Run it on the next proposal and measure whether the resulting edit fixes the rest of the task.')
    text(left,632,'What one extra test detected',16,'Times-Bold')
    columns=[left,341,420,535]
    for x,label in zip(columns,['Evaluation group','Defects','First test','From history']):
        text(x,612,label,9,'Helvetica-Bold',mute,'left' if x==left else 'center')
    line(603)
    for y,case in [(586,'exercise'),(566,'click-2365'),(546,'sympy-28696')]:
        if case=='exercise':
            label='32 exercises, chronological replay';d=selector['defects'];base=selector['budget']['1']['source'];caught=selector['budget']['1']['history']
        else:
            a=reviews[case]['all'];label=('Click' if case.startswith('click') else 'SymPy')+' review, later editors';d=a['wider_fail']
            base=a['budgets']['1']['source_caught'];caught=a['budgets']['1']['history_caught']
        text(left,y,label);text(columns[1],y,d,align='center');text(columns[2],y,base,align='center');text(columns[3],y,caught,10,'Helvetica-Bold',teal,'center')
    line(536)
    para(521,'The three exercise catches were the same right-fold mistake. The review test matched an expert-selected example on both projects. Removing repeated code and every training method left four detections across five distinct later methods.')
    text(left,457,'Did the next patch improve?',16,'Times-Bold')
    para(439,'Seven distinct failing implementations received two fresh editors each. Both editors learned that a regression check failed. One also saw its input, expected result and actual result.')
    columns=[left,318,428,538]
    for x,label in zip(columns,['Feedback','Calls','Selected test fixed','Full grade passed']):
        text(x,389,label,9,'Helvetica-Bold',mute,'left' if x==left else 'center')
    line(380)
    for y,arm,label in [(363,'notice','Failure notice'),(343,'witness','Notice and concrete example')]:
        v=w[arm];text(left,y,label);text(columns[1],y,v['assigned'],align='center')
        text(columns[2],y,v['signal_fixed'],align='center');text(columns[3],y,v['full'],10,'Helvetica-Bold',teal,'center')
    line(333)
    costs=[w[x]['time']['sum_editor_seconds'] for x in ('notice','witness')]
    para(317,f'Both complete repairs were on the same exercise. One Click edit fixed 48 failing inputs and broke 48 previously passing ones. The two arms used {costs[0]:.1f} and {costs[1]:.1f} summed editor-seconds.')
    text(left,254,'When a different answer is already correct',16,'Times-Bold')
    inc=acc['repair']['literal']['known_good_calls'];t=acc['repair']
    para(234,f"Eight of 128 fresh first patches passed their entire exercise suite and returned a different valid answer on a public input. They came from two exercises. Retrying seven distinct valid patches to match the reference consumed {inc['tokens']:,} tokens and {inc['sum_editor_seconds']:.1f} summed editor-seconds.")
    c.setFillColor(pale);c.roundRect(left,82,right-left,79,6,fill=1,stroke=0)
    text(left+12,140,'A rule to try in an agent',12,'Helvetica-Bold',teal)
    for i,s in enumerate(['Keep the failing input, the check that found it, and the permitted outputs.',
                          'Run it before accepting another patch on the same task. When it fails, give the',
                          'editor the observed mismatch. Compare which other inputs passed before and after.']):
        text(left+12,121-14*i,s,10)
    text(left,50,'Evidence from one editor model, repeated tasks and finite test suites. Study and receipts in the accompanying report.',8.3,color=mute)
    c.showPage();c.save()
    print(output)


if __name__=='__main__':
    main()
