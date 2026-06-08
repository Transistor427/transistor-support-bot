import json
from datetime import datetime, timezone
from pathlib import Path

from ingest.pdf_loader import load_pdfs
from ingest.telegram_parser import load_telegram_exports
from ingest.wiki_crawler import crawl_wiki
from rag.indexer import index_documents

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def main() -> None:
    manuals = load_pdfs(DATA_DIR / "manuals")
    wiki_docs = crawl_wiki()
    telegram_docs = load_telegram_exports(DATA_DIR / "telegram_exports")

    counts = {
        "manuals": index_documents("manuals", manuals),
        "wiki": index_documents("wiki", wiki_docs),
        "support_history": index_documents("support_history", telegram_docs),
    }

    manifest = {
        "built_at": datetime.now(timezone.utc).isoformat(),
        "counts": counts,
    }
    manifest_path = DATA_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("Index built:")
    for name, count in counts.items():
        print(f"  {name}: {count} chunks")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
