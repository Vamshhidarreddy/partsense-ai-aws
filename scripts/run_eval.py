
import json
import time
from pathlib import Path
from statistics import mean

from app.rag.retriever import retrieve


BENCHMARK_PATH = Path("eval/benchmark_v1.json")
RESULTS_PATH = Path("eval/results_v1.json")


def main():
    with BENCHMARK_PATH.open(encoding="utf-8") as f:
        benchmark = json.load(f)

    cases = benchmark["test_cases"]

    answerable_results = []
    missing_results = []
    all_latencies = []

    for case in cases:
        question = case["question"]
        expected_file = case["expected_file"]

        start = time.perf_counter()
        results = retrieve(question)
        latency = time.perf_counter() - start

        all_latencies.append(latency)

        filenames = [r["filename"] for r in results]

        print("\n" + "=" * 75)
        print(f"{case['id']}: {question}")
        print("Expected document:", expected_file or "NO DOCUMENT")
        print(f"Latency: {latency:.3f} seconds")

        for rank, result in enumerate(results, start=1):
            print(
                f"Rank {rank}: {result['filename']} | "
                f"Distance: {result['distance']:.4f}"
            )

        if expected_file:
            relevant_ranks = [
                rank
                for rank, filename in enumerate(filenames, start=1)
                if filename == expected_file
            ]

            hit = bool(relevant_ranks)
            reciprocal_rank = 1 / relevant_ranks[0] if hit else 0

            precision = (
                sum(name == expected_file for name in filenames)
                / len(filenames)
                if filenames else 0
            )

            result_data = {
                "id": case["id"],
                "expected_file": expected_file,
                "hit_at_5": hit,
                "relevant_ranks": relevant_ranks,
                "reciprocal_rank": reciprocal_rank,
                "precision_at_5": precision,
                "latency_seconds": latency,
            }

            answerable_results.append(result_data)

            print("Relevant ranks:", relevant_ranks)
            print("Hit@5:", hit)
            print(f"Precision@5: {precision:.2%}")

        else:
            missing_results.append({
                "id": case["id"],
                "retrieved_files": filenames,
                "latency_seconds": latency,
                "requires_abstention_test": True,
            })

            print("MISSING-EVIDENCE TEST")
            print("Retrieval alone cannot determine whether the final")
            print("answer should abstain. This requires an LLM test.")

    total = len(answerable_results)

    hit_rate = (
        mean([float(r["hit_at_5"]) for r in answerable_results])
        if total else 0
    )

    mrr = (
        mean([r["reciprocal_rank"] for r in answerable_results])
        if total else 0
    )

    precision = (
        mean([r["precision_at_5"] for r in answerable_results])
        if total else 0
    )

    report = {
        "benchmark": benchmark["benchmark_name"],
        "version": benchmark["version"],
        "total_questions": len(cases),
        "answerable_questions": total,
        "missing_evidence_questions": len(missing_results),
        "hit_at_5": hit_rate,
        "mrr": mrr,
        "mean_precision_at_5": precision,
        "average_retrieval_latency_seconds": mean(all_latencies),
        "answerable_results": answerable_results,
        "missing_evidence_results": missing_results,
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\n" + "=" * 75)
    print("PARTSENSE AI — BENCHMARK SUMMARY")
    print("Total questions:", len(cases))
    print("Answerable questions:", total)
    print("Missing-evidence questions:", len(missing_results))
    print(f"Hit@5: {hit_rate:.2%}")
    print(f"MRR: {mrr:.3f}")
    print(f"Mean Precision@5: {precision:.2%}")
    print(f"Average retrieval latency: {mean(all_latencies):.3f} seconds")
    print("\nDetailed results saved to:", RESULTS_PATH)


if __name__ == "__main__":
    main()
