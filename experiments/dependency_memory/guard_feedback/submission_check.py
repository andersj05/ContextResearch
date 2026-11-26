"""Post hoc recovery of two identical, out-of-contract one-line additions."""
from . import analysis, corrected
from .common import OUT,cases,read,save,sha


def check():
    corrected.setup()
    c=cases()['inflection-40']
    refs=read(OUT/'references.json.gz')[c['slug']]
    mem=read(OUT/'memories.json')[c['slug']]
    ids=['inflection-40-p3','inflection-40-p6']
    originals=[read(OUT/'actors/episodes'/(i+'.json'))['answer'] for i in ids]
    assert len(set(originals))==1
    marker,hunk,context,addition=originals[0].splitlines()
    assert marker=='PATCH' and hunk=='@@' and context.startswith(' ') and addition.startswith('+')
    old=context[1:]+'\n'
    assert c['starter'].count(old)==1
    src=c['starter'].replace(old,old+addition[1:]+'\n')
    grade=analysis.candidate_score(c,refs,mem['id'],src)
    data=dict(ids=ids,reply_sha256=sha(originals[0].encode()),source_sha256=sha(src.encode()),private_errors=grade['private_errors'],
              private_pass=grade['private_pass'],memory_pass=grade['memory_pass'],joint_pass=grade['joint_pass'],
              panel_new_failures=sorted((set(grade['bad'])-set(refs['historical_errors']))&set(refs['splits']['panel'])))
    save(OUT/'submission-sensitivity.json',data)
    print(data)


if __name__=='__main__':
    check()
