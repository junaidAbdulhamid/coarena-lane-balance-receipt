import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
BASE=Path(__file__).resolve().parent
DEMO=json.loads((BASE/"demo.json").read_text())
def run(d=None,raw=None):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"fixture.json";p.write_text(raw if raw is not None else json.dumps(d))
        result=subprocess.run([sys.executable,str(BASE/"main.py"),str(p)],capture_output=True,text=True)
        assert not result.stderr,result.stderr
        return result.returncode,json.loads(result.stdout)
def good():
    d=copy.deepcopy(DEMO);d["blocks"]=d["blocks"][:1];d["votes"]=d["votes"][:2];return d
class Tests(unittest.TestCase):
    def test_demo(self):
        code,out=run(DEMO)
        self.assertEqual(code,1);self.assertEqual(out["raw_eligible_votes"],{"A":5,"B":1,"tie":0})
        self.assertEqual(out["matched_votes"],{"A":3,"B":1,"tie":0})
        self.assertEqual((out["mirrored_blocks"],out["split_blocks"],out["both_left_blocks"]),(2,1,1))
    def test_ready(self): self.assertEqual(run(good())[0],0)
    def test_mirror_missing(self):
        d=good();d["votes"].pop();self.assertIn("incomplete_mirror_coverage",run(d)[1]["gate_reasons"])
    def test_duplicate_orientation(self):
        d=good();d["votes"][1]["left"]="A";self.assertEqual(run(d)[1]["blocks"][0]["issues"],["ambiguous_or_missing_orientation"])
    def test_judge_reused(self):
        d=good();d["votes"][1]["judge_id"]=d["votes"][0]["judge_id"];self.assertEqual(run(d)[1]["blocks"][0]["issues"],["judge_reused"])
    def test_budget_changes(self):
        d=good();d["votes"][0].update(left_budget=9,right_budget=9);self.assertEqual(run(d)[1]["blocks"][0]["issues"],["cross_orientation_budget_mismatch"])
    def test_exclusions(self):
        for change,issue in [({"blind":False},"blindness_failed"),({"completed":False},"incomplete_run"),({"trusted":False},"untrusted_vote"),({"right_budget":9},"unequal_lane_budget"),({"task_revision":"r2"},"task_revision_mismatch"),({"block_id":"other"},"unexpected_block")]:
            with self.subTest(issue=issue):
                d=good();d["votes"][1].update(change);code,out=run(d)
                self.assertEqual(code,1);self.assertIn(issue,out["exclusions"][0]["issues"])
    def test_two_ties(self):
        d=good()
        for v in d["votes"]:v["winner"]="tie"
        code,out=run(d);self.assertEqual(code,0);self.assertEqual(out["consistent_blocks"]["tie"],1)
    def test_right_twice(self):
        d=good()
        for v in d["votes"]:v["winner"]="right"
        code,out=run(d);self.assertEqual(code,1);self.assertEqual(out["both_right_blocks"],1)
    def test_duplicate_vote(self):
        d=good();d["votes"].append(d["votes"][0]);self.assertEqual(run(d)[0],2)
    def test_duplicate_block(self):
        d=good();d["blocks"].append(d["blocks"][0]);self.assertEqual(run(d)[0],2)
    def test_bool_budget(self):
        d=good();d["votes"][0]["left_budget"]=True;self.assertEqual(run(d)[0],2)
    def test_invalid(self):
        for raw in ('[]','not json','{"x":NaN}','{"x":1,"x":2}','['*15000+'0'+']'*15000):
            with self.subTest(raw=raw[:50]):self.assertEqual(run(raw=raw)[0],2)
if __name__=="__main__":unittest.main()
