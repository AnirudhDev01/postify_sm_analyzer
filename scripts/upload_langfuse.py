import json
import sys
from pathlib import Path
from langfuse import Langfuse
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from postify.config import settings

def main():
    lf = Langfuse(
        public_key=settings.LANGFUSE_PUBLIC_KEY,
        secret_key=settings.LANGFUSE_SECRET_KEY,
        host=settings.LANGFUSE_HOST,
    )
    dataset_name = "postify-golden-posts"
    lf.create_dataset(name=dataset_name)

    data_path = Path("data/golden_posts.jsonl")
    for line in data_path.read_text().splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        lf.create_dataset_item(
            dataset_name=dataset_name,
            input={"post_content": item["post_content"]},
            expected_output=item["expected"],
            metadata={"id": item["id"]},
        )
    print(f"Uploaded golden dataset to Langfuse: {dataset_name}")

if __name__ == "__main__":
    main()