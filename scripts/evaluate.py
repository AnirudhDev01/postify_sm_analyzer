import json
from pathlib import Path
from postify.pipeline import analyze_post
DELAY_SECONDS = 18
def main():
    data_path = Path("data/golden_posts.jsonl")
    records = [json.loads(line) for line in data_path.read_text().splitlines() if line.strip()]

    correct = {"tone": 0, "intent": 0, "communication_style": 0}
    total = len(records)

    for rec in records:
        res = analyze_post(rec["post_content"], use_cache=False)
        for key in correct:
            if res.get(key) == rec["expected"][key]:
                correct[key] += 1
        print(f"[{rec['id']}] Tone: {res.get('tone')} | Intent: {res.get('intent')} | Style: {res.get('communication_style')}")

    print("\n--- Accuracy ---")
    for key, hits in correct.items():
        print(f"{key:20}: {hits}/{total} ({hits/total:.1%})")

if __name__ == "__main__":
    main()