"""Check whether the next historical Click method exactly restored its pre-singleton parent."""
from ..repair_check_pilot.intake import query, read, save
from .blobs import fetch
from .design import section
from .frame import OUT


def main():
    case = "click-2365"
    source = read(OUT/"formatting-sources.json")[case]
    start = source["pins"]["start"]["commit"]
    doc = """query($oid:GitObjectID!){repository(owner:"pallets",name:"click"){
      object(oid:$oid){... on Commit{oid parents(first:1){nodes{oid committedDate messageHeadline}}}}}}"""
    commit = query(doc,oid=start)["repository"]["object"]
    parent, = commit["parents"]["nodes"]
    assert commit["oid"]==start and parent["committedDate"] < source["cutoff"]
    blob, = fetch(source["repo"],[(parent["oid"],source["path"])])
    method = section(blob.pop("text"),"get_metavar","Choice")
    next_method = read(OUT/"formatting-methods.json")[case]["next"]["method"]
    data = dict(start=start,parent=parent,parent_blob=blob,method=method,identical_to_next=method==next_method)
    path = OUT/"click-reversion.json"
    if path.exists():
        assert read(path)==data
    else:
        save(path,data)
    print("identical pre-singleton and postdecision methods:",data["identical_to_next"])


if __name__=="__main__":
    main()
