"""End-to-end local conversion test. Requires an FFmpeg executable."""
import pathlib
import struct
import subprocess
import sys
import tempfile

ff = sys.argv[1] if len(sys.argv) > 1 else "ffmpeg"
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    for sound in (True, False):
        source = root / f"{sound}.mp4"
        args = [ff, "-nostdin", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=20"]
        if sound:
            args.extend(["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000"])
        subprocess.run(args + ["-t", "1", "-c:v", "libx264", str(source)], check=True)
        video_id = "BMtest00001" if sound else "BMtest00002"
        subprocess.run([sys.executable, "tools/prepare.py", str(source), video_id, str(root),
                        "--ffmpeg", ff], check=True)
        clip = root / video_id
        assert len(list(clip.glob("*.bmf"))) == 20
        frames = [(clip / f"{i}.bmf").read_bytes() for i in range(20)]
        for i, frame in enumerate(frames):
            assert len(frame) == 235212
            assert struct.unpack_from("<4sII", frame) == (b"BMF1", i, 20)
            assert any(frame[230412:]) == sound
        assert frames[0][12:230412] != frames[-1][12:230412]
print("Audio and silent MP4 conversion tests passed")
