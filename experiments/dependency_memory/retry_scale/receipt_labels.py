"""Compare researcher-read invocation and outcome labels with the extractor's fixed audit samples."""
from collections import Counter
from .common import OUT,read,save

# Ordered by the frozen digest-ranked sample. P/F refer to the visible runner summary.
# U includes filtered, empty or cached-only receipts lacking a new execution verdict.
NAMES={'P':'pass','F':'test_failure','Z':'no_tests','U':'unknown','D':'dependency','E':'test_error',
       'C':'command_failure','M':'mixed','I':'infrastructure'}
ORIGINAL='P Z P P U P U U P U P F D P P F U P U U P P F U U P E P P P F P P P U F F P U P'.split()
VALIDATION='U I C P P D P M P U P P P U F U P P P P'.split()


def main():
    records=read(OUT/'trace-events.json.gz')
    current={(r['id'],t['seq']):t['verdict'] for r in records for t in r.get('tests',[])}
    audit={}
    for label,name,verdicts,missed in [('development','trace-audit-sample.json',ORIGINAL,{17:'D',19:'P',36:'C'}),
                                       ('validation','trace-validation-sample.json',VALIDATION,{})]:
        frame=read(OUT/name)['selected']
        assert len(verdicts)==len(frame['recognized'])
        rows=[]
        for stratum,entries in frame.items():
            for i,(digest,ident,seq) in enumerate(entries):
                runner=stratum=='recognized' or i in missed
                expected=verdicts[i] if stratum=='recognized' else missed.get(i)
                auto=current.get((ident,seq))
                rows.append(dict(id=digest,frame=stratum,runner=runner,expected=NAMES.get(expected),
                                 detected=auto is not None,extracted=auto))
        ours=[v for v in rows if v['runner']]
        audit[label]=dict(rows=rows,recognized=len(frame['recognized']),excluded=len(frame['keyword_excluded']),
            runner_in_recognized=sum(v['runner'] for v in rows if v['frame']=='recognized'),
            runner_in_excluded=sum(v['runner'] for v in rows if v['frame']=='keyword_excluded'),
            outcome_agreement=sum(v['extracted']==v['expected'] for v in ours),outcome_comparisons=len(ours),
            discordant=[v['id'] for v in ours if v['extracted']!=v['expected']])
    save(OUT/'trace-audit-results.json',audit)
    print({k:{n:v for n,v in a.items() if n not in ('rows','discordant')} for k,a in audit.items()})


if __name__=='__main__':
    main()
