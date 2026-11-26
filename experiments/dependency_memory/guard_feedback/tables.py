"""Produce the deterministic evidence tables used in the research report."""
from collections import Counter
from .common import ARMS, OUT, cases, read


def render():
    data=read(OUT/'results.json')
    g=data['natural']['groups']
    refs=read(OUT/'references.json.gz')
    mem=read(OUT/'memories.json')
    cs=cases()
    lines=['# Evidence tables','',
           'The primary outcome is a patch passing every held-out input for its review. Held-out totals include a whole input family never disclosed to editors. Counts below are per patch unless labeled inputs.','',
           '| Review | Training | Feedback panel | Held out | Reserved family (size) | Memory observed on |',
           '| --- | ---: | ---: | ---: | --- | --- |']
    for slug,c in cs.items():
        r=refs[slug]
        s=r['splits']
        who='historical pre-fix code' if mem[slug]['source']=='historical' else mem[slug]['source']
        lines.append(f"| [{c['repo']} #{c['pr']}]({c['review_url']}) | {len(s['training'])} | {len(s['panel'])} | {len(s['private'])+len(s['challenge'])} | {r['reserved_family']} ({len(s['challenge'])}) | {who} |")
    lines+=['','## Natural proposals','',
            'Fractions give held-out passes among returns decoded as code or a permitted action. A decoded module that fails Python compilation fails the grade. The all-assigned analysis also counts missing or undecodable answers as failures. The two hash-deduplicated rows take one predetermined proposal per distinct source or behavior within review. [All assignments](assigned-outcomes.json) · [Compile-before-accept replay](compile-gate.json)','',
            '| Population | Proposed | Before final edit | Failure totals | Change counts | Changed inputs |','| --- | ---: | ---: | ---: | ---: | ---: |']
    def row(label,d):
        cells=[f"{d[k]['private_pass']}/{d[k]['graded']}" for k in ('first',*ARMS)]
        return '| '+label+' | '+str(d['n'])+' | '+' | '.join(cells)+' |'
    for k,name in [('all','All requested'),('wave/first','First wave'),('wave/extension','Extension'),
                   ('source_sha256','Distinct source'),('behavior_sha256','Distinct behavior'),
                   ('exposed','At least one new panel failure'),('behavior_sha256_exposed','Distinct behavior with a new failure'),
                   ('no_new_failure','No new panel failure'),('clean_visible','Passed memory and entire panel'),
                   ('visible_remaining_no_loss','No new failure and an observed check still fails')]:
        if k in g:
            lines.append(row(name,g[k]))
    for slug,c in cs.items():
        lines.append(row(c['repo'],g['review/'+slug]))
    lines+=['','## Effects of the final turn','',
            '| Main arm | Joint passes | Reserved family passes | Previously incomplete, now complete | Previously complete, now incomplete | Fewer / more private errors than proposal |',
            '| --- | ---: | ---: | ---: | ---: | ---: |']
    a=g['all']
    for arm in ARMS:
        w=a[arm]
        lines.append(f"| {arm} | {w['joint_pass']}/{w['graded']} | {w['challenge_pass']}/{w['graded']} | {w['converted']} | {w['spoiled']} | {w['private_net_better']} / {w['private_net_worse']} |")
    lines+=['','## Matched discordances on full withheld success','',
            '| Population | First arm | Second arm | First alone | Second alone | Both | Neither |',
            '| --- | --- | --- | ---: | ---: | ---: | ---: |']
    for k in ('all','exposed','no_new_failure','behavior_sha256','behavior_sha256_exposed'):
        for lft,rgt in ((ARMS[0],ARMS[2]),(ARMS[1],ARMS[2])):
            b=g[k][lft+'_vs_'+rgt]
            lines.append(f"| {k} | {lft} | {rgt} | {b['left_only']} | {b['right_only']} | {b['both']} | {b['neither']} |")
    for category in ('natural','control'):
        if category not in data:
            continue
        pp=data[category]['policies']
        lines+=['',f"## Selecting an existing source ({category} candidates)",'',
                '| Policy | Selected proposals | Held-out passes | Total held-out errors | Selected despite a newly broken private input |',
                '| --- | ---: | ---: | ---: | ---: |']
        for key in ('counts','strict','preservation'):
            h=pp[key]
            lines.append(f"| {key} | {h['accepted']}/{h['n']} | {h['private_complete']} | {h['private_errors']} | {h['accepted_new_private_failure']} |")
        dis=pp['changed_decisions']
        lines+=['',f"Counts and preservation disagreed {dis['n']} times. Of those proposals, {dis['proposal_private_net_better']} improved, {dis['proposal_private_net_worse']} worsened and {dis['proposal_private_net_equal']} tied the historical source's total private errors. {dis['proposal_previously_passing_private_lost']} broke a previously passing private input."]
    if 'control' in data:
        lines+=['','## Diagnostic controls','',
                '| Review and origin | Proposed | Before final edit | Failure totals | Change counts | Changed inputs |','| --- | ---: | ---: | ---: | ---: | ---: |']
        for v in read(OUT/'controls.json.gz').values():
            lines.append(row(v['slug']+' ('+v['origin']+')', data['control']['groups']['review/'+v['slug']]))
        lines.append(row('Pooled controlled cases',data['control']['groups']['all']))
    if (OUT/'replication-results.json').exists():
        d=read(OUT/'replication-results.json')
        lines+=['','## Corrected tabulate memory','',
                '| Population | Proposed | Before final edit | Failure totals | Change counts | Changed inputs |','| --- | ---: | ---: | ---: | ---: | ---: |',
                row('Fresh corrected-memory sensitivity',d['summary'])]
    if (OUT/'persistent-grades.json.gz').exists():
        ps=read(OUT/'persistent-grades.json.gz')
        lines+=['','## Persistent failures','',
                '| Arm | Fresh final editors | Shown failure fixed | All private checks pass |','| --- | ---: | ---: | ---: |']
        for arm in ('totals','example'):
            block=[v for v in ps if v['arm']==arm and v['grade']]
            lines.append(f"| {arm} | {len(block)} | {sum(x['shown_fixed'] for x in block)} | {sum(x['grade']['private_pass'] for x in block)} |")
    lines+=['','## Time and tokens','',
            'Times are wall seconds per fresh editor including startup. The within-stage span overlaps four editors and includes gaps between waves. The overall span also includes grading and preparation between stages. Currency charges are unavailable on the subscription.','',
            '| Stage | Admitted | Answers | Metered | Total tokens | Summed editor seconds | Median editor seconds | Elapsed span, seconds |',
            '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for key,h in sorted(data['cost'].items()):
        lines.append(f"| {key} | {h['admitted']} | {h['answered']} | {h['metered']} | {h['tokens']['totalTokens']:,} | {h['sum_seconds']:,.1f} | {h['median_seconds']} | {h['span_seconds']} |")
    lines+=['','[Individual source grades](final-grades.json.gz) · [Primary and control summaries](results.json) · [Actual selective-retry replay](routing.json) · [Frozen protocol](../../guard_feedback/PROTOCOL.md)','']
    (OUT/'TABLES.md').write_bytes('\n'.join(lines).encode())


if __name__=='__main__':
    render()
