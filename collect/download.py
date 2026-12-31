"""Download the Hindi audio and the extra models (about 230 MB), at the exact versions we tested."""
import shutil
import urllib.request
from pathlib import Path

HF = "https://huggingface.co"
DATA = "ae834af9e9bddf73d1f550c190aaeb99bf31f523"
INDIC, MOIN, DEVESHU = "caced04159b8396d4e04aba04f46a19e5befa83b", "240cf262e5e2f63f329a015182549d65feca1eff", "e752654a4826039f76df85bb63c74294b68ffa13"
FILES = {
    "data/validation-00000-of-00001.parquet": f"{HF}/datasets/livekit/eot-bench-data/resolve/{DATA}/data/hi/validation-00000-of-00001.parquet",
    "models/indic-base-fp32.onnx": f"{HF}/adimyth/indic-smart-turn/resolve/{INDIC}/indic-smart-turn-base-fp32.onnx",
    "models/indic-tiny-int8.onnx": f"{HF}/adimyth/indic-smart-turn/resolve/{INDIC}/indic-smart-turn-tiny-int8.onnx",
    "models/moin-8s.onnx": f"{HF}/codewithmoin/smart-turn-hinglish/resolve/{MOIN}/smart_turn_8s.onnx",
    "models/deveshu-int8.onnx": f"{HF}/deveshu/hinglish-turn-detector/resolve/{DEVESHU}/model_int8.onnx",
}

if __name__ == "__main__":
    for path, url in FILES.items():
        out = Path(path)
        if out.exists():
            print("have", path)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        part = out.with_suffix(".part")
        with urllib.request.urlopen(url, timeout=60) as r, open(part, "wb") as f:
            shutil.copyfileobj(r, f)
        part.replace(out)
        print(f"downloaded {path} ({out.stat().st_size / 1e6:.0f} MB)")
