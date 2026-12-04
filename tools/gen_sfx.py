"""Tạo hiệu ứng âm thanh bằng ElevenLabs Sound Effects (chủ dự án 2026-12-04: "sfx thì eleven lab có rồi").

    python tools/gen_sfx.py <tên> "<mô tả bằng tiếng Anh>" [--sec 0.8] [--influence 0.5] [--db -1]

Khoá đọc từ biến môi trường ELEVENLABS_API_KEY, không in ra và không ghi vào file. Lưu bản gốc (mp3) cùng lời nhắc ở design/sfx/<tên>/,
cắt lặng hai đầu, đưa đỉnh về --db dBFS, làm mờ 15 ms cuối rồi ghi assets/sfx/<tên>.ogg và một dòng trong assets/sfx/SOURCES_ELEVENLABS.md.
Chỉ gửi đi lời mô tả âm thanh; không gửi gì về người chơi hay dự án.
"""
import hashlib, json, os, subprocess, sys, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.elevenlabs.io/v1/sound-generation"


def main() -> int:
    a = sys.argv[1:]
    opt = {"--sec": None, "--influence": 0.5, "--db": -1.0}
    for k in list(opt):
        if k in a:
            i = a.index(k); opt[k] = float(a[i + 1]); del a[i:i + 2]
    name, text = a[0], a[1]
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        print("thiếu ELEVENLABS_API_KEY"); return 2
    d = ROOT / "design" / "sfx" / name; d.mkdir(parents=True, exist_ok=True)
    body = {"text": text, "prompt_influence": opt["--influence"]}
    if opt["--sec"]:
        body["duration_seconds"] = opt["--sec"]
    req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        raw = urllib.request.urlopen(req, timeout=120).read()
    except urllib.error.HTTPError as e:
        print("lỗi", e.code, e.read().decode("utf-8", "replace")[:300]); return 1
    (d / "raw.mp3").write_bytes(raw)
    (d / "prompt.txt").write_text(text + "\n", encoding="utf-8")
    out = ROOT / "assets" / "sfx" / f"{name}.ogg"
    # cắt lặng đầu và cuối, chuẩn đỉnh, làm mờ đuôi; mono 44,1 kHz để file nhỏ
    trim = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.01,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,afade=t=in:d=0.015,areverse"
    tmp = d / "trim.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(d / "raw.mp3"), "-af", trim, "-ac", "1", "-ar", "44100", str(tmp)], check=True)
    r = subprocess.run(["ffmpeg", "-i", str(tmp), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    peak = float(r.split("max_volume:")[1].split("dB")[0]) if "max_volume:" in r else 0.0
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-af", f"volume={opt['--db'] - peak:.2f}dB", "-c:a", "libvorbis", "-q:a", "4", str(out)], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.strip() or 0)
    tmp.unlink()
    log = {"tool": "ElevenLabs Sound Effects API", "date": date.today().isoformat(), "seconds_asked": opt["--sec"], "prompt_influence": opt["--influence"], "sha256_raw": hashlib.sha256(raw).hexdigest(), "seconds_out": round(dur, 2)}
    (d / "log.json").write_text(json.dumps(log, indent=1), encoding="utf-8")
    src = ROOT / "assets" / "sfx" / "SOURCES_ELEVENLABS.md"
    head = ["# Âm thanh tạo bằng ElevenLabs", "",
            "Chủ dự án 2026-12-04: \"sfx thì eleven lab có rồi\". Tạo bằng ElevenLabs Sound Effects API qua `tools/gen_sfx.py` (khoá của chủ dự án, đọc từ biến môi trường).",
            "Quyền dùng thương mại phụ thuộc gói của tài khoản ElevenLabs (gói trả phí được dùng thương mại; gói miễn phí thì không và phải ghi công).",
            "Xử lý sau: cắt lặng hai đầu, chuẩn đỉnh, mono 44,1 kHz, nén Ogg Vorbis. Bản gốc và lời nhắc ở `design/sfx/<tên>/`.", "",
            "| File | Ngày | Lời nhắc | Dài (giây) | SHA-256 bản gốc (16 ký tự đầu) |", "|---|---|---|---|---|"]
    rows = [l for l in (src.read_text(encoding="utf-8").splitlines()[len(head):] if src.exists() else []) if l.startswith("| `") and not l.startswith(f"| `{name}.ogg`")]
    rows.append(f"| `{name}.ogg` | {log['date']} | {text} | {log['seconds_out']} | {log['sha256_raw'][:16]}… |")
    src.write_text("\n".join(head + sorted(rows)) + "\n", encoding="utf-8")
    print(f"{name}.ogg {dur:.2f}s peak {peak:.1f} dB -> {opt['--db']} dB, {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
