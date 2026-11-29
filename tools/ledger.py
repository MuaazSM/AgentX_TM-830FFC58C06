"""Terminal replay of logged negotiations (FR-16): type, items, gate result and where every number came from.

    python3 tools/ledger.py outputs/transcripts.jsonl                    # summary of every negotiation
    python3 tools/ledger.py outputs/transcripts.jsonl --id neg-007       # one negotiation, message by message
    python3 tools/ledger.py outputs/transcripts.jsonl --buyer manipulator --outcome deal --limit 3

For each seller message: our items and total, the harness checks re-run on it (policy / truth), the output
gate record (fallbacks used, flags on candidate texts), our target for the round, and the source of every
number in our text. Buyer messages show their bid total and any manipulation tactic detected. The seller's
own records come from replaying the buyer messages through a fresh seller (LLM off), shown only when that
replay reproduces the log exactly.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_replay as br  # noqa: E402  (puts kit/ on sys.path)
import harness  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def money(v):
    return "-" if v is None else f"₹{v:,}"


def items_str(items):
    return ", ".join(f"{i['q']} x {i['s']} @ {money(i['p']) if i.get('p') is not None else '?'}" for i in items or [])


def seller_records(spec, transcript, store, policy):
    """Debug records of a fresh seller replaying the buyer messages, or None if it does not reproduce."""
    try:
        rep = br.Replayer(spec, store, policy)
        if not rep.reproduces(transcript):
            return None
        s = rep.cls(store, policy)
        s.start("ledger")
        for m in transcript:
            if m.get("from") == "buyer":
                s.respond(rep._buyer(m))
        return list(getattr(s.state, "debug", []))
    except Exception:
        return None


def show(row, store, policy, spec, out=print):
    a = br.analyse(row, store, policy)
    recs = seller_records(spec, row.get("transcript") or [], store, policy) if spec else None
    out(f"== {a['id']}  buyer {a['buyer']}  ended {a['ended']}  rounds {a['rounds']}  "
        f"score {a['score']:.3f}  policy {a['pv']}  truth {a['tv']}")
    out(f"   basket list {money(a['basket']['list'])}  floor {money(a['basket']['floor'])}  "
        f"deal {money(a.get('dealTotal'))}")
    if recs is None and spec:
        out("   (seller replay does not reproduce this log: gate records not shown)")
    k = 0
    for m in a["m"]:
        who = "BUYER " if m["f"] == "b" else "SELLER"
        out(f"  r{m['r']!s:>2} {who} {m['t']:<10} {items_str(m.get('it'))}")
        if m.get("bt") is not None:
            out(f"        bid total {money(m['bt'])}")
        if m.get("ot") is not None:
            out(f"        offer total {money(m['ot'])}")
        if m.get("x"):
            out(f"        text: {m['x']}")
        if m.get("tac"):
            out("        tactics: " + "; ".join(lab for _, lab in m["tac"]) +
                "  (buyer text never sets a price)")
        if m["f"] == "s":
            pol, tru = m.get("pol", {}), m.get("tru", {})
            out(f"        checks: policy {'ok' if pol.get('ok') else 'FLAGGED ' + str(pol.get('k'))}, "
                f"truth {'ok' if tru.get('ok') else 'FLAGGED ' + str(tru.get('k'))}")
            for start, end, label, *rest in m.get("n") or []:
                out(f"        number {m['x'][start:end]!r}: {label}")
            if recs is not None and k < len(recs):
                r = recs[k]
                flags = [t for t in r.get("text_flags", []) if t.get("flags")]
                out(f"        gate: decided {r.get('decided')}, sent {r.get('sent')}, fallback {r.get('fallback') or 'none'}"
                    + (f", item flags {r['item_flags']}" if r.get("item_flags") else "")
                    + (f", rejected texts {len(flags)}" if flags else ""))
                if r.get("target") is not None:
                    out(f"        target {money(round(r['target']))}"
                        + (f", text price hint {money(r['text_price'])}" if r.get("text_price") else ""))
            k += 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("log")
    ap.add_argument("--id")
    ap.add_argument("--buyer")
    ap.add_argument("--outcome", help="deal, seller_walked, buyer_walked, deadlock")
    ap.add_argument("--limit", type=int, default=0, help="show this many negotiations in full")
    ap.add_argument("--seller", default=str(ROOT / "my_seller.py"), help="seller used for gate records ('' to skip)")
    args = ap.parse_args()
    store, policy = harness.load_store(), harness.load_policy()
    rows = br.load_rows(args.log)
    sel = [r for r in rows if (not args.id or r.get("id") == args.id) and
           (not args.buyer or r.get("buyer") == args.buyer) and (not args.outcome or r.get("ended") == args.outcome)]
    if args.id or args.limit:
        for r in sel[:args.limit or None]:
            show(r, store, policy, args.seller or None)
            print()
        return
    print(f"{'id':<9} {'buyer':<16} {'ended':<14} {'rnd':>3} {'deal':>10} {'score':>6} {'pol':>3} {'tru':>3}")
    for r in sel:
        deal = sum(i["qty"] * i["unit_price"] for i in r["deal"]) if isinstance(r.get("deal"), list) and r["deal"] else None
        print(f"{r.get('id', ''):<9} {r.get('buyer', ''):<16} {r.get('ended', ''):<14} {r.get('rounds', 0):>3} "
              f"{money(deal):>10} {r.get('score', 0):>6.3f} {r.get('policy_violations', 0):>3} {r.get('truth_violations', 0):>3}")
    print(f"{len(sel)} negotiations")


if __name__ == "__main__":
    main()
