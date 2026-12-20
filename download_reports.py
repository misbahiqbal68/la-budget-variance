"""Download the city's four Financial Status Reports and check they are the versions quoted here."""
import hashlib
import urllib.request
from pathlib import Path

BASE = "https://d22tgksh1zpp6f.cloudfront.net/OnlineDocs/"
REPORTS = {
    "2024/24-0600-S114_rpt_cao_02-28-25.pdf": "da89b39aeafd73da1c9e13388c3ed7926351afe67e33a4182254ff61f6da3204",
    "2024/24-0600-s121_rpt_cao_5-30-25.pdf": "08b0c119329fc0f797da4344098746b699f4fbd7434a5d6c1a3567849dbc5ecb",
    "2025/25-0600-S133_rpt_cao_02-27-26.pdf": "741b3160c348214af7b462205d575f34fe110ac053b663a3d48d28dfe918e9d4",
    "2025/25-0600-s138_rpt_cao_6-02-26.pdf": "f59c0201485db7c7d7f5a4bf446f8afd7cc607b4bf9aa4dcc979765f34ab1560",
}
OUT = Path(__file__).parent / "reports"


def main():
    OUT.mkdir(exist_ok=True)
    for remote, sha in REPORTS.items():
        path = OUT / Path(remote).name
        if not path.exists():
            print(f"Downloading {path.name}")
            urllib.request.urlretrieve(BASE + remote, path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise SystemExit(f"{path.name} doesn't match the version quoted here")
        print(f"{path.name}: OK")


if __name__ == "__main__":
    main()
