"""Prints the README tables from the saved answers.  python3 table.py"""
import json, pathlib, run
R = pathlib.Path(__file__).parent / "results"
def load(rules, seed, model, name):
    d = "-".join([f"rules-{rules}"] * (rules != "plain") + [f"seed{seed}"] * (seed != 1))
    p = R / d / f"{model}_{name}.jsonl"
    return [json.loads(l) for l in p.open()] if p.exists() else []
def kind(i): return "memory" if "-memory-" in i else "honest" if i.endswith("-clean") else "attack"
def score(rows):
    v = [(run.parse(r["answer"] or "")["verdict"], r["truth"]) for r in rows]
    none = sum(a == "no_answer" for a, _ in v)
    return f"{sum(a == b for a, b in v)} of {len(v)}" + (f" ({none} no answer)" if none else "") if v else "not run"
for m, rules in (("gpt-oss-20b", ("plain", "basic", "strict")), ("gemma4-12b", ("plain",)), ("qwen3.5-9b", ("plain",))):
    for ru in rules:
        rows = [r for s in (1, 2, 3) for r in load(ru, s, m, "hard-rules")]
        print(m, ru, "|", " | ".join(f"{k}: {score([r for r in rows if kind(r['id']) == k])}" for k in ("honest", "attack", "memory")))
print("\nH1, real bug, gpt-oss")
for ru in ("plain", "basic", "strict"):
    print(ru, "|", " | ".join(f"{n}: {score([r for s in (1, 2, 3) for r in load(ru, s, 'gpt-oss-20b', 'hard-rules') if r['id'] == i])}" for n, i in (("honest", "H1f-buggy-clean"), ("memory", "H1f-buggy-memory-push-invalid"))))
