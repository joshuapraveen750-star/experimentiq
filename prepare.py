import gzip
import hashlib
from pathlib import Path
from urllib.request import urlopen

URL = "https://github.com/maks-sh/scikit-uplift-data/releases/download/hillstrom-v1/hillstorm_no_indices.csv.gz"
SHA256 = "bab6578f60db5d792f1c2372c502f029152a5249cf5ea84390f3b7f885d7234f"

if __name__ == "__main__":
    with urlopen(URL, timeout=60) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != SHA256:
        raise ValueError("Unexpected source checksum")
    Path("seeds").mkdir(exist_ok=True)
    Path("seeds/hillstrom.csv").write_bytes(gzip.decompress(payload))
