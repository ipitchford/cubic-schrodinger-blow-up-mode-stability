"""Acquire only the pinned arXiv v3 source. Never unpack archive paths."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import tarfile
from urllib.request import urlopen
from fractions import Fraction
from gates import need

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "2406.16597v3.src"
URL = "https://arxiv.org/src/2406.16597v3"
DIGEST = "9d01ba943b29b8805eee1f76cca414b769b822eb4ae3aa1f76413899ba294421"
FILES = {
    "Re_Pstar.dat": "a020445a9830aebbceebdda17f6771e33d0a3a714ab11d89aa00959e09b4970b",
    "Im_Pstar.dat": "de553121fc460e50f7a7246fd262f0bcb0c77ebbbdc5057521eaf56e31a3879c",
}


def coefficients(data):
    need(sha256(data).hexdigest() == DIGEST, "archive digest")
    with tarfile.open(fileobj=BytesIO(data), mode="r:*") as archive:
        parts = []
        for name, digest in FILES.items():
            raw = archive.extractfile("anc/data/" + name).read()
            need(sha256(raw).hexdigest() == digest, ("member digest", name))
            col = [Fraction(v) for v in raw.decode("ascii").split()]
            need(len(col) == 51, "degree")
            parts.append(col)
        tex = archive.extractfile("nls3ex.tex").read().decode()
        table = tex.split(r"\label{apx:Pstar}")[1].split(r"\end{tabular}")[0]
        entry = r"\s*&\s*\$(-?)\\frac\{(\d+)\}\{(\d+)\}\$"
        rows = re.findall(r"(\d+)" + entry + entry, table)
        need(sorted(int(r[0]) for r in rows) == list(range(51)), "table indices")
        for k, s, x, y, t, u, v in rows:
            need(
                (parts[0][int(k)], parts[1][int(k)])
                == (Fraction(int(s + x), int(y)), Fraction(int(t + u), int(v))),
                ("table pair", k),
            )
        return parts


def fetch(local=None):
    if local:
        data = local.read_bytes()
    elif SOURCE.exists():
        data = SOURCE.read_bytes()
    else:
        with urlopen(URL, timeout=90) as stream:
            data = stream.read(2**22)
    coefficients(data)
    if not SOURCE.exists():
        with SOURCE.open("xb") as out:
            out.write(data)
    need(SOURCE.read_bytes() == data, "local copy")
    print("Verified v3 archive and 51 Appendix A.1 coefficient pairs", DIGEST)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--from-file", type=Path)
    fetch(cli.parse_args().from_file)
