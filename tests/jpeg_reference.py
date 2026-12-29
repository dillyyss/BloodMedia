"""Compare the Blood decoder against Pillow for an FFmpeg MJPEG frame.
Run from the repository root with Marrow, Blood, Pillow and FFmpeg installed.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from PIL import Image

ff = sys.argv[1] if len(sys.argv) > 1 else "ffmpeg"
Path("build").mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir="build") as tmp:
    work = Path(tmp)
    src = work / "bloodmedia"
    shutil.copytree("bloodmedia", src)
    jpg = work / "test.jpg"
    subprocess.run([ff, "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=320x180",
                    "-frames:v", "1", "-pix_fmt", "yuvj444p", "-q:v", "4",
                    "-c:v", "mjpeg", str(jpg)], check=True)
    pixels = Image.open(jpg).convert("RGB").tobytes()
    data = jpg.read_bytes()
    code = """namespace bloodmedia

priv fn digit(c: u8) -> u8 {
    if c >= 97u8 { return c-87u8 }
    c-48u8
}
priv fn unhex(src: [u8],mut out: [u8]) {
    for i in 0u64..out.len() {
        out[i] = digit(src[i*2u64])*16u8+digit(src[i*2u64+1u64])
    }
}
test "FFmpeg JPEG decoded against independent RGB reference" {
    let bytes = Vec.filled<u8>(JPEG_BYTESu64,0u8)
    let expected = Vec.filled<u8>(172800u64,0u8)
    let pixels = Vec.filled<u8>(230400u64,0u8)
    let encoded = bytes.view_of_mut()
    let rgb = expected.view_of_mut()
    let dst = pixels.view_of_mut()
    unhex("HEX_SOURCE",mut encoded)
"""
    code = code.replace("JPEG_BYTES", str(len(data))).replace("HEX_SOURCE", data.hex())
    for i in range(0, len(pixels), 9600):
        code += f'    unhex("{pixels[i:i+9600].hex()}",mut rgb[{i}u64..{i+9600}u64])\n'
    code += """    assert decode_jpeg(encoded,mut dst)
    let error = 0i64
    for i in 0u64..57600u64 {
        assert dst[i*4u64+3u64] == 255u8
        for c in 0u64..3u64 {
            let delta = dst[i*4u64+c].to_i64()-rgb[i*3u64+c].to_i64()
            assert delta >= -4i64 && delta <= 4i64
            if delta < 0i64 { error -= delta } else { error += delta }
        }
    }
    assert error < 17280i64
}
"""
    (src / "compare.blood").write_text(code, encoding="utf8")
    run = subprocess.run(["marrow", "test", str(src), "--all-errors"], stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    print(run.stdout[:1500])
    if run.returncode or "failed=0" not in run.stdout or "refused=0" not in run.stdout:
        raise SystemExit("Decoder comparison failed")
