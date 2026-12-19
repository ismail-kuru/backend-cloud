"""Write the new version into the VERSION file.

semantic-release runs this in its "prepare" step, right after it has decided the next version:
    python publish/bump_version.py 1.2.3
"""

import re
import sys
from pathlib import Path

VERSION_FILE = Path(__file__).resolve().parent.parent / "VERSION"
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def main():
    if len(sys.argv) != 2 or not SEMVER.match(sys.argv[1]):
        sys.exit("Usage: python publish/bump_version.py MAJOR.MINOR.PATCH")
    version = sys.argv[1]
    old = VERSION_FILE.read_text().strip() if VERSION_FILE.exists() else "none"
    VERSION_FILE.write_text(version + "\n")
    print(f"VERSION: {old} -> {version}")


if __name__ == "__main__":
    main()
