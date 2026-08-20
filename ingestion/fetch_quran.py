"""يجيب نص القرآن كامل من alquran.cloud ويحفظه محليًا كـ JSON."""

import json
import os
import time
import requests

EDITION = "quran-uthmani"
OUTPUT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "quran_docs.json")


def fetch_all_ayahs(edition: str = EDITION) -> list[dict]:
    """Fetch all ayahs from alquran.cloud API, one surah at a time."""
    docs = []
    for surah_num in range(1, 115):
        print(f"  جاري تحميل سورة {surah_num}/114 ...")
        resp = requests.get(
            f"https://api.alquran.cloud/v1/surah/{surah_num}/{edition}",
            timeout=30,
        )
        resp.raise_for_status()
        surah = resp.json()["data"]
        for ayah in surah["ayahs"]:
            docs.append({
                "content": ayah["text"],
                "metadata": {
                    "surah_number": surah_num,
                    "surah_name": surah["name"],
                    "surah_english_name": surah["englishName"],
                    "ayah_number": ayah["numberInSurah"],
                    "juz": ayah["juz"],
                    "revelation_type": surah["revelationType"],
                    "ref": f"{surah_num}:{ayah['numberInSurah']}",
                },
            })
        # Small delay to be respectful to the API
        time.sleep(0.2)
    return docs


if __name__ == "__main__":
    # Ensure data directory exists
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    print("بدء تحميل نص القرآن الكريم من alquran.cloud ...")
    docs = fetch_all_ayahs()
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(docs, f, ensure_ascii=False, indent=2)
    print(f"✅ تم حفظ {len(docs)} آية في {OUTPUT_PATH}")
