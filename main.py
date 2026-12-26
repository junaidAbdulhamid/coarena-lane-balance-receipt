"""Check mirrored side-assignment evidence for synthetic blind comparisons."""
import argparse
import json
import sys
from pathlib import Path

def ident(x): return isinstance(x, str) and bool(x.strip())

def unique_object(pairs):
    result = {}
    for key,value in pairs:
        if key in result: raise ValueError("duplicate JSON key")
        result[key]=value
    return result

def invalid_constant(value): raise ValueError("nonfinite JSON number")

def audit(data):
    if not isinstance(data,dict): raise ValueError("expected object")
    blocks, votes=data.get("blocks"),data.get("votes")
    if not isinstance(blocks,list) or not blocks or not isinstance(votes,list):
        raise ValueError("nonempty blocks list and votes list required")
    manifest={}
    for item in blocks:
        if not isinstance(item,dict) or not all(ident(item.get(k)) for k in ("block_id","task_revision")):
            raise ValueError("block identity and task revision required")
        if item["block_id"] in manifest: raise ValueError("duplicate block ID")
        manifest[item["block_id"]]=item["task_revision"]
    slots={block:{"A_left":[], "B_left":[]} for block in manifest}
    exclusions=[]; seen=set(); raw={"A":0,"B":0,"tie":0}
    for v in votes:
        if not isinstance(v,dict) or not all(ident(v.get(k)) for k in ("block_id","task_revision","vote_id","judge_id")):
            raise ValueError("vote identity fields required")
        if v["vote_id"] in seen: raise ValueError("duplicate vote ID")
        seen.add(v["vote_id"])
        if v.get("left") not in ("A","B") or v.get("winner") not in ("left","right","tie"):
            raise ValueError("left must be A/B and winner left/right/tie")
        if any(type(v.get(k)) is not bool for k in ("blind","completed","trusted")):
            raise ValueError("blind, completed, trusted must be boolean")
        if any(type(v.get(k)) is not int or v[k]<=0 for k in ("left_budget","right_budget")):
            raise ValueError("budgets must be positive integers")
        block=v["block_id"]; issues=[]
        if block not in manifest:
            issues.append("unexpected_block")
        elif v["task_revision"]!=manifest[block]: issues.append("task_revision_mismatch")
        if not v["blind"]: issues.append("blindness_failed")
        if not v["completed"]: issues.append("incomplete_run")
        if not v["trusted"]: issues.append("untrusted_vote")
        if v["left_budget"]!=v["right_budget"]: issues.append("unequal_lane_budget")
        if issues:
            exclusions.append({"vote_id":v["vote_id"],"issues":issues})
            continue
        winner=v["winner"]
        choice="tie" if winner=="tie" else v["left"] if winner=="left" else ("B" if v["left"]=="A" else "A")
        raw[choice]+=1
        slots[block][v["left"]+"_left"].append((choice,v["judge_id"],v["left_budget"],winner))
    statuses=[]; controlled={"A":0,"B":0,"tie":0}; eligible_blocks=0; same_winner={"A":0,"B":0,"tie":0}; split=0; left_twice=right_twice=0
    for block,sides in slots.items():
        a,b=sides["A_left"],sides["B_left"]
        issues=[]
        if len(a)!=1 or len(b)!=1:
            issues.append("ambiguous_or_missing_orientation")
        elif a[0][1]==b[0][1]:
            issues.append("judge_reused")
        elif a[0][2]!=b[0][2]:
            issues.append("cross_orientation_budget_mismatch")
        if issues:
            status="unmatched"
        else:
            eligible_blocks+=1
            x,y=a[0][0],b[0][0]
            controlled[x]+=1; controlled[y]+=1
            if x==y:
                same_winner[x]+=1; status="consistent_"+x
            else:
                split+=1; status="split"
            if a[0][3]==b[0][3]=="left": left_twice+=1
            if a[0][3]==b[0][3]=="right": right_twice+=1
        statuses.append({"block_id":block,"status":status,"issues":issues,"A_left_votes":len(a),"B_left_votes":len(b)})
    reasons=[]
    if exclusions: reasons.append("excluded_votes")
    if eligible_blocks!=len(manifest): reasons.append("incomplete_mirror_coverage")
    if split: reasons.append("orientation_disagreement")
    return {"decision":"HOLD" if reasons else "READY","gate_reasons":reasons,
            "expected_blocks":len(manifest),"mirrored_blocks":eligible_blocks,"raw_eligible_votes":raw,
            "matched_votes":controlled,"consistent_blocks":same_winner,"split_blocks":split,
            "both_left_blocks":left_twice,"both_right_blocks":right_twice,
            "blocks":statuses,"exclusions":exclusions}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fixture",type=Path);args=p.parse_args()
    try:
        data=json.loads(args.fixture.read_text(encoding="utf-8"),object_pairs_hook=unique_object,parse_constant=invalid_constant)
        result=audit(data)
    except (ValueError,OSError,UnicodeError,RecursionError) as e:
        print(json.dumps({"decision":"INVALID","error":str(e)}));return 2
    print(json.dumps(result,indent=2));return int(result["decision"]!="READY")

if __name__=="__main__": sys.exit(main())
