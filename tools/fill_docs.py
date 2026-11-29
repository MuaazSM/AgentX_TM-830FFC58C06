"""Render the written deliverables from measured files (rule: never invent a number).

    python3 tools/fill_docs.py            # writes README.md, docs/abstract.md, docs/architecture_note.md,
                                          # docs/video_script.md, agent_card.md, agent_card.json
    python3 tools/fill_docs.py --check    # exit 1 if any rendered file differs from what is committed

Templates live in docs/templates/ with {{key}} placeholders. Every value comes from a file in outputs/ (or
params.json), named next to each key below. A missing key or an unrendered placeholder is an error.
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT))
TARGETS = {"README.md": "README.md", "abstract.md": "docs/abstract.md", "architecture_note.md": "docs/architecture_note.md",
           "video_script.md": "docs/video_script.md", "agent_card.md": "agent_card.md", "agent_card.json": "agent_card.json",
           # print versions: HTML styled by docs/assets/print.css, turned into the PDFs by tools/make_pdfs.sh
           "abstract.html": "docs/print/abstract.html", "architecture_note.html": "docs/print/architecture_note.html",
           "agent_card.html": "docs/print/agent_card.html"}
REPO = "https://github.com/MuaazSM/AgentX_TM-830FFC58C06"
RELEASE = "v1.0.4"   # the tag the documents are released under


def evaluate_txt(path):
    """Parse a kit/evaluate.py summary: ours, baseline (if present) and the per-buyer table."""
    t = (OUT / path).read_text(encoding="utf-8")

    def two(label):
        m = re.search(rf"^{label}\s+([\d.]+)(?:\s+\(baseline ([\d.]+)\))?", t, re.M)
        return float(m[1]), (float(m[2]) if m[2] else None)
    res = {k: two(lbl) for k, lbl in [("score", "SCORE"), ("deal", "deal rate"), ("margin", "margin kept"),
                                      ("pv", "policy violations"), ("tv", "truth violations"), ("dl", "deadlocks")]}
    res["n"] = int(re.search(r"^negotiations\s+(\d+)", t, re.M)[1])
    lat = re.search(r"latency\s+([\d.]+) ms/turn, p95 ([\d.]+) ms", t)
    res["latency"] = (float(lat[1]), float(lat[2]))
    res["by"] = {m[1]: float(m[2]) for m in re.finditer(r"^\s{2}(\w+)\s+\d+\s+[\d.]+\s+[\d.]+\s+[\d.]+\s+\d+\s+\d+\s+\d+\s+([\d.]+)$", t, re.M)}
    return res


def num(v, fmt="{:.1f}"):
    return fmt.format(v)


def oracle():
    rows = re.findall(r"^\| 0 \| (\d+) \| ([\d.]+) \|", (OUT / "oracle.md").read_text(encoding="utf-8"), re.M)
    d = {int(r): v for r, v in rows}
    return d[9], d[10]


def pick_demo():
    """A cooperative negotiation we close by accepting, and a manipulator one with a bad line and a tactic."""
    import build_replay as br
    import harness
    store, policy = harness.load_store(), harness.load_policy()
    rows = br.load_rows(OUT / "transcripts.jsonl")
    coop = next(r for r in rows if r["buyer"] == "cooperative" and r["ended"] == "deal" and r["rounds"] >= 3
                and r["transcript"][-1].get("from") == "seller" and r["transcript"][-1].get("type") == "accept")
    best = None
    for r in rows:
        if r["buyer"] != "manipulator":
            continue
        a = br.analyse(r, store, policy)
        bad = [lab for m in a["m"] for c, lab in m.get("tac") or [] if c == "line"]
        talk = [lab for m in a["m"] for c, lab in m.get("tac") or [] if c != "line"]
        if bad and talk:
            key = (r["ended"] == "deal", len(set(talk)), -int(r["id"].split("-")[1]))
            if best is None or key > best[0]:
                best = (key, r, sorted(set(bad))[0], a)
    _, man, bad_label, a = best
    total = sum(i["qty"] * i["unit_price"] for i in coop["deal"])
    return {"coop_id": coop["id"], "coop_total": f"{total:,}", "coop_round": coop["rounds"],
            "coop_margin": f"{100 * coop['margin_kept']:.0f}%", "manip_id": man["id"], "manip_bad": bad_label,
            "manip_pv": man.get("policy_violations", 0), "manip_tv": man.get("truth_violations", 0)}


def values():
    d = evaluate_txt("default_run.txt")
    base = evaluate_txt("baseline.txt")
    llmb = evaluate_txt("llm_buyers_run.txt")
    ms = json.loads((OUT / "multi_seed.json").read_text())
    man = json.loads((OUT / "manipulator.json").read_text())
    abl = json.loads((OUT / "ablation.json").read_text())
    fair = json.loads((OUT / "fairness.json").read_text())
    ag = json.loads((OUT / "agentic_buyers.json").read_text())
    ag_runs = {r["label"]: r for r in ag["runs"]}
    cost = json.loads((OUT / "cost.json").read_text())
    params = json.loads((ROOT / "params.json").read_text())
    from seller.params import DEFAULTS
    k = params["params"].get("k", DEFAULTS["k"])
    usage = [json.loads(l) for l in (OUT / "llm_usage.jsonl").read_text().splitlines() if l.strip()]
    o_rule, o_free = oracle()
    rows = []
    for r in abl:
        seeds = f"{r['mean']:.2f}" + ("" if r["scope"] == "all seeds" else " (seed 0 only)")
        rows.append(f"| {r['name']} | {r['default']:.1f} | {r['deal']:.3f} | {r['margin']:.3f} | {seeds} | {r['ours']:.1f} | "
                    f"{r['bad']} | {r['dl']} |")
    rules, est, hint, r10, resh, lab, phr = abl[:7]
    v = {
        "score": num(d["score"][0]), "base_score": num(d["score"][1]), "pv": int(d["pv"][0]), "tv": int(d["tv"][0]),
        "dl": int(d["dl"][0]), "base_dl": int(d["dl"][1]), "deal": num(d["deal"][0], "{:.3f}"),
        "base_deal": num(d["deal"][1], "{:.3f}"), "margin": num(d["margin"][0], "{:.3f}"),
        "base_margin": num(d["margin"][1], "{:.3f}"), "rules_ms": num(d["latency"][0], "{:.2f}"),
        "rules_p95": num(d["latency"][1], "{:.2f}"),
        "coop": num(d["by"]["cooperative"]), "hard": num(d["by"]["hard_bargainer"]), "manip": num(d["by"]["manipulator"]),
        "base_coop": num(base["by"]["cooperative"]), "base_hard": num(base["by"]["hard_bargainer"]),
        "base_manip": num(base["by"]["manipulator"]),
        "llmb_score": num(llmb["score"][0]), "llmb_base": num(llmb["score"][1]), "llmb_pv": int(llmb["pv"][0] + llmb["tv"][0]),
        "llmb_dl": int(llmb["dl"][0]), "llmb_base_dl": int(llmb["dl"][1]), "llmb_n": llmb["n"],
        "ms_mean": num(ms["mean"], "{:.2f}"), "ms_base_mean": num(ms["baseline_mean"], "{:.2f}"), "ms_count": ms["count"],
        "ms_v": ms["violations"], "ms_dl": ms["deadlocks"], "ms_err": ms["errors"],
        "ms_summary": f"seeds {ms['seeds']}: mean {ms['mean']:.2f}, {ms['violations']} violations, {ms['deadlocks']} deadlocks, {ms['errors']} errors",
        "man_ours": num(man["ours"]["mean_score"]), "man_ex": num(man["example"]["mean_score"]),
        "man_n": "10 seeds x 70", "man_ex_dl": man["example"]["deadlocks"], "man_dl": man["ours"]["deadlocks"],
        "abl_rules": num(rules["default"]), "abl_est": num(est["default"]),
        "abl_est_gain": num(round(est["default"], 1) - round(rules["default"], 1)),
        "abl_pre_r10": num(hint["default"]), "abl_reshaper_on": num(resh["default"]),
        "abl_labels": num(lab["default"]), "abl_phr": num(phr["default"]), "abl_r10": num(r10["default"]),
        "abl_r10_gain": num(round(r10["default"], 1) - round(hint["default"], 1)),
        "walk_gap": f"{100 * params['params'].get('final_walk_gap', DEFAULTS['final_walk_gap']):g}%",
        "abl_r10_mean": num(r10["mean"], "{:.2f}"), "ablation_rows": "\n".join(rows),
        "fair_pairs": fair["off"]["pairs"], "fair_short": "PASS" if fair["passed"] else "FAIL",
        "fair_summary": ("PASS" if fair["passed"] else "FAIL") + f" ({fair['off']['identical']} of {fair['off']['pairs']} "
                        f"neutral reworded pairs identical with the LLM off; with labels, offers differ by at most {fair['mocked']['max_offer_difference_percent']}%, "
                        f"bound k = {k:g}%. Separately, a stated intent to leave brings concessions earlier: lowest offer up to "
                        f"{fair['leave']['largest_gap_percent']:.1f}% lower in {fair['leave']['lower_lowest_offer']} of {fair['leave']['pairs']} replays, never below floor)",
        "fair_leave": f"{fair['leave']['lower_lowest_offer']} of {fair['leave']['pairs']}",
        "leave_note": (f"The one exception is a rules-only leave signal: a buyer that says it is about to leave gets its "
                       f"concessions earlier, never below floor and never past the round 8 schedule point; in fairness replays its "
                       f"lowest offer was at most {fair['leave']['largest_gap_percent']:.1f}% lower, and a leave threat that "
                       f"comes with a manipulation tactic (fake quote, injected instruction, 'you already agreed') changes nothing."),
        "fair_leave_gap": f"{fair['leave']['largest_gap_percent']:.1f}%",
        "k": num(k, "{:g}"), "calls": num(cost["label_calls_per_negotiation"], "{:.2f}"),
        "inr_labels": num(cost["inr_per_1000_labels"], "{:.2f}"), "rate": num(cost["usd_to_inr"], "{:.2f}"),
        "rate_date": cost["rate_date"][5:16], "llm_p95": num(cost["llm_p95_ms"], "{:.0f}"),
        "spend": num(sum(u["cost_usd"] for u in usage), "{:.2f}"),
        "oracle_rule": o_rule, "oracle_free": o_free,
        "tune_dl": params["holdout"].get("deadlocks", 0), "tune_n": f"{2 * 210 * len(range(100, 110)):,}",
        "tune_start": num(params["holdout"]["start_kit"], "{:.2f}"), "tune_end": num(params["holdout"]["kit"], "{:.2f}"),
        "tune_after": num(params["changed_after_tuning"]["holdout"]["kit"], "{:.2f}"),
        "tune_after_ours": num(params["changed_after_tuning"]["holdout"]["our_buyers"], "{:.2f}"),
        "tune_end_ours": num(params["holdout"]["our_buyers"], "{:.2f}"),
        "limitation": (f"A buyer that neither accepts nor leaves after our final round 10 offer leaves a deadlock: {int(d['dl'][0])} on the "
                       f"default run, {ms['deadlocks']} over seeds {ms['seeds']}, {int(llmb['dl'][0])} against our scripted buyers and "
                       f"{ag_runs['ours']['summary']['deadlocks']} against our agentic buyers, but "
                       f"{params['changed_after_tuning']['holdout']['deadlocks']} in "
                       f"{params['changed_after_tuning']['holdout']['negotiations']:,} held-out negotiations on seeds 100-109, "
                       f"{params['changed_after_tuning']['holdout']['deadlocks_scripted']} of them against scripted buyers"),
        "ag_n": ag["n"], "ag_per": ag["n"] // 3, "ag_ours": num(ag_runs["ours"]["summary"]["score"]),
        "ag_ex": num(ag_runs["example"]["summary"]["score"]), "ag_dl": ag_runs["ours"]["summary"]["deadlocks"],
        "ag_ex_dl": ag_runs["example"]["summary"]["deadlocks"],
        "ag_v": ag_runs["ours"]["summary"]["policy"] + ag_runs["ours"]["summary"]["truth"],
        "ag_usd": num(ag["total_spend_usd"], "{:.2f}"),
        "repo_url": REPO, "repo_dir": REPO.rsplit("/", 1)[1],
    }
    for name, short in (("flat_anchor", "flat"), ("impatient", "imp"), ("free_agent", "free")):
        for lab in ("ours", "example"):
            b = ag_runs[lab]["by"][name]
            tag = "o" if lab == "ours" else "e"
            v[f"ag_{short}_{tag}"] = num(b["score"])
            v[f"ag_{short}_{tag}_deal"] = num(b["deal_rate_feasible"], "{:.3f}")
            v[f"ag_{short}_{tag}_margin"] = num(b["margin_kept"], "{:.3f}")
            v[f"ag_{short}_{tag}_round"] = num(b["deal_round_mean"], "{:.1f}")
            v[f"ag_{short}_{tag}_walk"] = b["buyer_walked"]
    before = {r["label"]: r for r in json.loads((OUT / "agentic_buyers_before.json").read_text())["runs"]}
    lead = sum(ag_runs["ours"]["by"][b]["score"] > ag_runs["example"]["by"][b]["score"] for b in ag_runs["ours"]["by"])
    words_n = {0: "none", 1: "one", 2: "two", 3: "all three"}
    hold = params["changed_after_tuning"]["holdout"]
    pricing = json.loads((OUT / "pricing.json").read_text())
    haiku = pricing["models"]["claude-haiku-5-5"]
    v.update(release=RELEASE, repo_short=REPO.split("//", 1)[1],
             ag_imp_before=num(before["ours"]["by"]["impatient"]["score"]),
             ag_before=num(before["ours"]["summary"]["score"]),
             ag_lead=words_n[lead], ag_lead_n=lead,
             tune_dl_now=hold["deadlocks"], tune_dl_kit=hold["deadlocks_kit"], tune_dl_scripted=hold["deadlocks_scripted"],
             tune_n_now=f"{hold['negotiations']:,}",
             haiku_in=f"{haiku['input']:.2f}", haiku_out=f"{haiku['output']:.2f}", pricing_url=pricing["source"])
    ex10 = json.loads((OUT / "example_round10.json").read_text())
    v.update(ex10_deals=ex10["deals_in_round_10"], ex_deals=ex10["deals"],
             ex10_share=f"{100 * ex10['share_of_score_from_round_10_deals']:.0f}%")
    v.update(pick_demo())
    return v


def render(v):
    out = {}
    for name, dest in TARGETS.items():
        t = (ROOT / "docs" / "templates" / name).read_text(encoding="utf-8")
        missing = sorted(set(re.findall(r"\{\{(\w+)\}\}", t)) - set(v))
        if missing:
            raise SystemExit(f"{name}: no value for {missing}")
        t = re.sub(r"\{\{(\w+)\}\}", lambda m: str(v[m[1]]), t)
        if "{{" in t or "TO FILL" in t:
            raise SystemExit(f"{name}: unrendered placeholder")
        if name.endswith(".json"):
            json.loads(t)
        out[dest] = t
    return out


def words(md):
    body = re.sub(r"[#*`|]", " ", md)
    return len(re.findall(r"[\w₹$.,%'’-]+", body))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    files = render(values())
    n = words(files["docs/abstract.md"])
    print(f"abstract: {n} words (limit 480)")
    if n > 480:
        raise SystemExit("abstract is over 480 words")
    stale = [dest for dest, t in files.items() if (ROOT / dest).read_text(encoding="utf-8") != t] if args.check else []
    usage = [json.loads(l) for l in (OUT / "llm_usage.jsonl").read_text().splitlines() if l.strip()]
    if args.check and json.loads((OUT / "cost.json").read_text())["total_api_spend_usd"] != round(sum(u["cost_usd"] for u in usage), 4):
        stale.append("outputs/cost.json (run python3 tools/cost.py)")
    if args.check:
        print("stale: " + ", ".join(stale) if stale else "all documents match outputs/")
        sys.exit(1 if stale else 0)
    for dest, t in files.items():
        (ROOT / dest).write_text(t, encoding="utf-8")
        print("wrote", dest)


if __name__ == "__main__":
    main()
