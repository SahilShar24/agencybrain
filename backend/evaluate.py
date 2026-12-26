import json
import time
import sys
from rag import answer_question
from search import hybrid_search
from scope import check_scope

CLIENT = "GreenLeaf Organics"
PAUSE = 3  # seconds between cases, to stay under free-tier rate limits


def norm(text: str) -> str:
    return " ".join(text.lower().replace("’", "'").replace("*", "").split())


def with_retry(fn, *args):
    err = None
    for _ in range(3):
        try:
            return fn(*args)
        except Exception as e:
            err = e
            time.sleep(20)
    raise err


def answer_ok(answer: str, groups: list[list[str]]) -> bool:
    a = norm(answer)
    return all(any(norm(alt) in a for alt in group) for group in groups)


def pct(n, total):
    return f"{n}/{total} ({100 * n / total:.0f}%)" if total else "n/a"


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "eval_set.json"
    print(f"Running test set: {path}")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    results = {"qa": [], "refusal": [], "scope": []}
    latencies = []

    print("\n=== Question answering ===")
    for item in data["qa"]:
        start = time.time()
        chunks = with_retry(hybrid_search, item["question"], CLIENT, 5)
        out = with_retry(answer_question, item["question"], CLIENT)
        latencies.append(time.time() - start)

        hit = any(norm(item["evidence"]) in norm(c["content"]) for c in chunks)
        correct = answer_ok(out["answer"], item["expected"])
        results["qa"].append({"question": item["question"], "retrieval_hit": hit,
                              "correct": correct, "answer": out["answer"]})
        print(f"{'PASS' if correct else 'FAIL'} | retrieval {'hit ' if hit else 'MISS'} | {item['question']}")
        time.sleep(PAUSE)

    print("\n=== Refusal tests (should say not found) ===")
    for question in data["refusal"]:
        out = with_retry(answer_question, question, CLIENT)
        refused = "couldn't find this" in norm(out["answer"])
        results["refusal"].append({"question": question, "refused": refused, "answer": out["answer"]})
        print(f"{'PASS' if refused else 'FAIL'} | {question}")
        time.sleep(PAUSE)

    print("\n=== Scope check ===")
    total_clauses = verified_clauses = 0
    for item in data["scope"]:
        out = with_retry(check_scope, item["request"], CLIENT)
        ok = out["verdict"] in item["accept"]
        for c in out["clauses"]:
            total_clauses += 1
            verified_clauses += 1 if c["verified"] else 0
        results["scope"].append({"request": item["request"], "verdict": out["verdict"],
                                 "accepted": item["accept"], "correct": ok})
        print(f"{'PASS' if ok else 'FAIL'} | got {out['verdict']:<13} | {item['request']}")
        time.sleep(PAUSE)

    qa = results["qa"]
    summary = {
        "retrieval_hit_rate": pct(sum(r["retrieval_hit"] for r in qa), len(qa)),
        "answer_accuracy": pct(sum(r["correct"] for r in qa), len(qa)),
        "refusal_accuracy": pct(sum(r["refused"] for r in results["refusal"]), len(results["refusal"])),
        "scope_verdict_accuracy": pct(sum(r["correct"] for r in results["scope"]), len(results["scope"])),
        "quote_verification_rate": pct(verified_clauses, total_clauses),
        "avg_seconds_per_question": round(sum(latencies) / len(latencies), 1) if latencies else None,
    }

    print("\n=== SUMMARY ===")
    for key, value in summary.items():
        print(f"{key:<26} {value}")

    out_path = path.replace(".json", "_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "details": results}, f, indent=2)
        
    print(f"\nSaved details to {out_path}")


if __name__ == "__main__":
    main()