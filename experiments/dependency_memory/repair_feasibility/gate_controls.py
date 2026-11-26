"""Calibrate the generic retry auditor from independently enumerated answers."""
from .data import save
from .oracles import LCS, TOPO, brute_strings, graph_domain, valid_graph, valid_string
from .retry_design import RETRY


def exact(example,output):
    return output==example['reference']


def validity(example,output):
    return (valid_string if example['task']==LCS else valid_graph)(example['args'],output)


def main():
    rows=[]
    def add(task,args,ref,values,allowed):
        for tag,candidate in values.items():
            key=tuple(candidate) if isinstance(candidate,list) else candidate
            rows.append(dict(id=task+'/'+tag,input=dict(task=task,args=args,reference=ref),output=candidate,valid=key in allowed))
    args=['TATAGC','TAGCAG']
    add(LCS,args,'TAAG',{'reference':'TAAG','alternative':'TAGC','too-short':'TA','length-only':'ZZZZ'},brute_strings(*args))
    graph,legal=next((g,p) for g,p in graph_domain() if len(g['edges'])==2 and len(p)>1)
    ordered=sorted(legal); ref=list(ordered[0])
    add(TOPO,[graph],ref,{'reference':ref,'alternative':list(ordered[-1]),
        'wrong-order':ref[::-1],'duplicate':[0,0,1,2],'missing':ref[:-1]},legal)
    save(RETRY/'controls.json',rows)


if __name__=='__main__': main()
