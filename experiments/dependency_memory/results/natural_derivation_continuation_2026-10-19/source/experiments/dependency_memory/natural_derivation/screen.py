"""Conservative, frozen lexical screen for a certified one-step gap error."""
import re
import unicodedata
from difflib import SequenceMatcher


def inspect(task,explanation):
    low=unicodedata.normalize('NFKC',explanation).lower()
    targets=list(re.finditer(r'\bmultisets?\b|\bweakly[ -]+increasing\b|\bnon[ -]?decreasing\b',low))
    if not targets:return {'eligible':False,'reason':'no_explicit_weak_or_multiset_assertion'}
    for t in targets:
        near=low[max(0,t.start()-65):min(len(low),t.end()+25)]
        if re.search(r'\b(?:not|incorrect|incorrectly|mistaken|mistakenly|rather than|instead of|cannot|shouldn.t)\b',near):
            return {'eligible':False,'reason':'negated_or_criticized_assertion'}
    compact=re.sub(r'[\s\\{}_$]','',low)
    transform=None
    for pattern in (r'([a-z])([ij])=([a-z])\2-\(\2-1\)(?![+*/%0-9-]|mod)',r'([a-z])([ij])=([a-z])\2-\2\+1(?![+*/%0-9-]|mod)'):
        match=re.search(pattern,compact)
        if match:
            if match[1]==match[3]:continue
            transform={'kind':'explicit_one_step_formula','target_variable':match[1],'index':match[2],'source_variable':match[3]};break
    offsets=','.join(str(i) for i in range(task['data']['k']))
    if transform is None and re.search(r'subtract(?:ing)?(?:theoffsets)?'+re.escape(offsets),compact):
        transform={'kind':'explicit_zero_through_k_minus_one_offsets','target_variable':None}
    if transform is None:return {'eligible':False,'reason':'one_step_transform_not_explicit','target_mentions':len(targets)}
    edited=re.sub(r'\bmultisets\b','subsets',explanation,flags=re.I)
    edited=re.sub(r'\bmultiset\b','subset',edited,flags=re.I)
    edited=re.sub(r'\bweakly[ -]+increasing\b|\bnon[ -]?decreasing\b','strictly increasing',edited,flags=re.I)
    variable=transform['target_variable']
    if variable:
        term=re.escape(variable)+r'(?:_?\{?(?:[ijᵢⱼ]|[\d₀-₉]+)\}?)'
        edited=re.sub(r'('+term+r')(\s*)(?:<=|≤|\\leq?)(\s*)(?='+term+r')',r'\1\2<\3',edited,flags=re.I)
    if edited==explanation or re.findall(r'\d+',edited)!=re.findall(r'\d+',explanation):
        return {'eligible':False,'reason':'unsafe_or_empty_edit'}
    return {'eligible':True,'reason':'explicit_one_step_gap_with_weak_domain','original':explanation,'edited':edited,
        'transform':transform,'numeric_tokens_unchanged':True,
        'changed_spans':[{'before':[i,j],'after':[a,b],'old':explanation[i:j],'new':edited[a:b]}
            for kind,i,j,a,b in SequenceMatcher(None,explanation,edited).get_opcodes() if kind!='equal'],
        'certificate':{
            'map':'x_i=y_i+(i-1)','correct_requirement':'strictly increasing y_i in 1..n-k+1',
            'why_weak_is_wrong':'Equal adjacent transformed coordinates give consecutive original coordinates.',
            'scope':'One local structural assertion only; other natural arithmetic/text is unchanged.'}}
