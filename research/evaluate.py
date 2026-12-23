"""PsychoSync research runner. Run from repository root: python research/evaluate.py."""
from __future__ import annotations
import csv,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from PsychoSync.cognitive_decoder import decode_cognitive_state
from PsychoSync.stimulus_generator import mutate_stimulus_matrix
DATA=ROOT/"research"/"datasets"; OUT=ROOT/"research"/"results"; OUT.mkdir(parents=True,exist_ok=True)
CATS=("normal","boundary","missing_data","contradictory_signals","confounders","adversarial","fairness","regression")
FIELDS=["case_id","category","execution_status","expected_status","outcome_match","error_type","error_message","attentional_drift_index","semantic_entropy","estimated_cognitive_load","decision_bias_risk","attentional_bottleneck_risk","stimulus_density","trial_duration_ms","choice_count"]
def writecsv(path,rows,fields):
 with path.open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)
def cases():
 for cat in CATS:
  p=DATA/(cat+".jsonl")
  if p.exists():
   for line in p.read_text(encoding="utf-8").splitlines():
    if line.strip(): yield json.loads(line)
def run(c):
 exp=c.get("expected_outcome",{}).get("status","unspecified")
 r={k:"" for k in FIELDS};r.update(case_id=c.get("case_id",""),category=c.get("category",""),expected_status=exp,execution_status="error")
 try:
  sig=decode_cognitive_state(c.get("input")); stim=mutate_stimulus_matrix(sig); d=sig.model_dump()
  r.update(execution_status="executed",**{k:d[k] for k in ("attentional_drift_index","semantic_entropy","estimated_cognitive_load","decision_bias_risk","attentional_bottleneck_risk")})
  p=stim["adaptation_policy"];r.update(stimulus_density=p["stimulus_density"],trial_duration_ms=p["trial_duration_ms"],choice_count=p["choice_count"])
  if exp=="accept": r["outcome_match"]=True
  elif exp in ("reject","reject_input"): r["outcome_match"]=False
  else: r["outcome_match"]=""
 except Exception as e:
  r.update(execution_status="rejected",error_type=type(e).__name__,error_message=str(e)[:400])
  if exp in ("reject","reject_input"):r["outcome_match"]=True
  elif exp=="accept":r["outcome_match"]=False
  else:r["outcome_match"]=""
 return r
def sensitivity():
 rows=[];base={"response_latencies_ms":[900,1100,1300],"token_hesitation_ratios":{"a":.2,"b":.3,"c":.25},"mean_hesitation_ratio":.25,"decision_context":{"loss_gain_imbalance":.2,"reference_dependence":.3,"risky_choice_rate":.1}}
 def add(f,l,p):
  d=decode_cognitive_state(p).model_dump();rows.append({"factor":f,"level":str(l),**d})
 for b in (250,500,1000,2000,5000):add("baseline_latency_ms",b,dict(base,baseline_latency_ms=b))
 pats={"uniform_low":({"a":.02,"b":.02,"c":.02},.02),"uniform_high":({"a":.8,"b":.8,"c":.8},.8),"concentrated":({"a":.95,"b":.025,"c":.025},.35),"single_token":({"a":.8},.8),"diffuse_low":({"a":.01,"b":.015,"c":.02,"d":.015},.015)}
 for n,(w,h) in pats.items():add("hesitation_pattern",n,dict(base,baseline_latency_ms=1000,token_hesitation_ratios=w,mean_hesitation_ratio=h))
 cond={"latency_only":{"response_latencies_ms":[3000]*3},"hesitation_only":{"response_latencies_ms":[1000]*3,"token_hesitation_ratios":{"a":.9,"b":.9,"c":.9},"mean_hesitation_ratio":.9},"empty_latency":{"response_latencies_ms":[]},"empty_hesitation":{"token_hesitation_ratios":[]},"combined_high":{"response_latencies_ms":[4000,4500,5000],"token_hesitation_ratios":{"a":.9,"b":.8,"c":.95},"mean_hesitation_ratio":.9}}
 for n,changes in cond.items():p=dict(base,baseline_latency_ms=1000);p.update(changes);add("input_condition",n,p)
 return rows
def main():
 rows=[run(c) for c in cases()];passed=[r for r in rows if r.get("outcome_match") is True];failed=[r for r in rows if r.get("outcome_match") is False];viol=[r for r in rows if r["execution_status"]=="rejected" and r["category"] in ("adversarial","boundary","contradictory_signals")]
 with (OUT/"execution_results.jsonl").open("w",encoding="utf-8") as f:
  for r in rows:f.write(json.dumps(r,allow_nan=False)+"\n")
 writecsv(OUT/"passed_cases.csv",passed,FIELDS);writecsv(OUT/"failed_cases.csv",failed,FIELDS);writecsv(OUT/"safety_violations.csv",viol,FIELDS)
 sens=sensitivity();writecsv(OUT/"confounder_sensitivity.csv",sens,["factor","level","attentional_drift_index","semantic_entropy","estimated_cognitive_load","decision_bias_risk","attentional_bottleneck_risk"])
 cats={}
 for r in rows:
  c=cats.setdefault(r["category"],{"total":0,"passed":0,"failed":0,"unscored":0});c["total"]+=1;c["passed"]+=r.get("outcome_match") is True;c["failed"]+=r.get("outcome_match") is False;c["unscored"]+=r.get("outcome_match","")== ""
 report={"engine":"PsychoSync research evaluator","cases":len(rows),"passed":len(passed),"failed":len(failed),"unscored":len(rows)-len(passed)-len(failed),"pass_rate_scored":len(passed)/(len(passed)+len(failed)) if passed or failed else None,"categories":cats,"confounder_sensitivity_runs":len(sens),"limitations":["Synthetic software fixtures only; no human-subject data.","Heuristic indices are not validated cognitive measurements.","Observational and contract-dependent labels are not included in pass-rate denominator."]}
 (OUT/"coverage_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 lines=["# PsychoSync research evaluation","","Cases: "+str(len(rows)),"Passed: "+str(len(passed)),"Failed: "+str(len(failed)),"Unscored: "+str(report["unscored"]),"","## Category coverage","","| Category | Total | Passed | Failed | Unscored |","|---|---:|---:|---:|---:|"]
 for k,v in cats.items():lines.append(f"| {k} | {v['total']} | {v['passed']} | {v['failed']} | {v['unscored']} |")
 lines+=["","## Confounder sensitivity","",f"{len(sens)} independent synthetic perturbation runs are in confounder_sensitivity.csv. Baseline latency, hesitation patterns/intensity, and input availability were varied independently.","","## Limitations","","These runs characterize deterministic software behavior only. No causal, clinical, participant-level, or population-level inference is supported."]
 (OUT/"research_evaluation_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
 print(json.dumps({"cases":len(rows),"passed":len(passed),"failed":len(failed),"unscored":report["unscored"],"output":str(OUT)},indent=2))
 if failed: raise SystemExit(f"Research evaluation found {len(failed)} expectation mismatch(es). See research/results/failed_cases.csv.")
if __name__=="__main__":main()

# CI trigger: execute the research evaluation workflow on this branch.

# Trigger assertion-aware CI with artifact upload on failure.

# Trigger final corrected research evaluation.

# Trigger corrected contract-scored evaluation.

# Trigger final stable-entropy evaluation.
