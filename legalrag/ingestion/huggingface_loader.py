"""
Load Indian Supreme Court judgments from HuggingFace dataset.

Dataset: sinhal/Indian_Supreme_Court_Judgments
Usage:
    python -m legalrag.ingestion.huggingface_loader
    python -m legalrag.ingestion.huggingface_loader --target 200
"""

import argparse
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

PROCESSED_DIR = Path(__file__).resolve().parents[2] / "data" / "processed"

CATEGORY_KEYWORDS = {
    "bail_anticipatory_bail": [
        "anticipatory bail", "regular bail", "section 438", "section 439",
        "bail application", "grant of bail", "cancellation of bail",
    ],
    "criminal_procedure_arrest": [
        "arrest", "section 41", "custodial", "quashing", "section 482",
        "criminal procedure", "warrant", "remand",
    ],
    "constitutional_law": [
        "article 14", "article 21", "fundamental rights", "constitutional",
        "right to life", "equality", "article 19",
    ],
    "pmla_money_laundering": [
        "money laundering", "pmla", "prevention of money laundering",
        "proceeds of crime", "section 45 pmla", "enforcement directorate",
    ],
    "evidence_other_criminal_law": [
        "section 27 evidence", "circumstantial evidence", "criminal conspiracy",
        "indian evidence act", "confession", "witness", "section 302",
    ],
}

TARGET_PER_CATEGORY = 20


def classify_judgment(text: str) -> str | None:
    text_lower = text.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            return category
    return None


def load_from_huggingface(target_total: int = 100) -> None:
    try:
        from datasets import load_dataset
    except ImportError:
        raise ImportError("Run: pip install datasets")

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    logger.info("Loading dataset from HuggingFace (streaming)...")
    ds = load_dataset(
        "sinhal/Indian_Supreme_Court_Judgments",
        split="train",
        streaming=True,
    )

    per_category = target_total // len(CATEGORY_KEYWORDS)
    counts: dict[str, int] = {cat: 0 for cat in CATEGORY_KEYWORDS}
    total_saved = 0

    for record in ds:
        if total_saved >= target_total:
            break

        # Skip non-English and empty records
        lang = (record.get("language") or "").lower()
        if lang and lang not in ("english", "en", ""):
            continue

        full_text = (record.get("full_text") or "").strip()
        if not full_text or len(full_text) < 500:
            continue

        category = classify_judgment(full_text)
        if category is None:
            continue

        if counts[category] >= per_category:
            continue

        doc_id = str(record.get("csv_id") or record.get("case_no") or "").strip()
        if not doc_id:
            continue

        out_path = PROCESSED_DIR / f"{doc_id}.json"
        if out_path.exists():
            counts[category] += 1
            total_saved += 1
            continue

        pet = (record.get("pet") or "").strip()
        res = (record.get("res") or "").strip()
        title = f"{pet} vs {res}" if pet and res else doc_id

        normalized = {
            "document_id": doc_id,
            "title": title,
            "court": "Supreme Court of India",
            "date": str(record.get("judgment_dates") or ""),
            "text": full_text,
            "source_url": f"https://main.sci.gov.in/{record.get('temp_link', '')}",
            "num_cites": 0,
            "num_cited_by": 0,
            "categories": [],
            "related_queries": [],
            "metadata": {
                "outcome": record.get("outcome", ""),
                "bench": record.get("bench", ""),
                "sections_cited": record.get("sections_cited", ""),
                "text_length": record.get("text_length", len(full_text)),
            },
            "category": category,
        }

        with out_path.open("w", encoding="utf-8") as fh:
            json.dump(normalized, fh, ensure_ascii=False, indent=2)

        counts[category] += 1
        total_saved += 1
        logger.info("Saved [%s] %s (%s)", category, doc_id, title[:60])

    logger.info("\nDone! Total saved: %d", total_saved)
    for cat, count in counts.items():
        logger.info("  %-40s %d", cat, count)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=100)
    args = parser.parse_args()

    load_from_huggingface(target_total=args.target)
