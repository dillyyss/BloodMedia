"""Prepare a short local video for the BloodMedia playback prototype."""
import argparse
import pathlib
import re
import struct
import subprocess
import tempfile

FRAME = 320 * 180 * 4
AUDIO = 2400 * 2


def prepare(source, video_id, root, ffmpeg):
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Expected an 11-character video ID")
    if not source.is_file():
        raise ValueError("Expected a local video file")
    root.mkdir(parents=True, exist_ok=True)
    target = root / video_id
    if target.exists():
        raise FileExistsError(target)
    cmd = [ffmpeg, "-nostdin", "-v", "error", "-protocol_whitelist", "file",
           "-i", str(source.resolve())]
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        path = pathlib.Path(tmp)
        out = path / "clip"
        out.mkdir()
        audio = path / "a.raw"
        subprocess.run(cmd + ["-map", "0:v:0", "-t", "60.05", "-vf",
            "fps=20,scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2:black",
            "-pix_fmt", "yuvj444p", "-c:v", "mjpeg", "-q:v", "4", "-start_number", "0",
            str(path / "%d.jpg")], check=True)
        count = len(list(path.glob("*.jpg")))
        if not 1 <= count <= 1200:
            raise ValueError("Use a clip between 0.05 and 60 seconds")
        probe = subprocess.run(cmd[:2] + ["-hide_banner", "-protocol_whitelist",
            "file", "-i", str(source.resolve())], capture_output=True)
        if re.search(rb"Stream #0:[^\n]*: Audio:", probe.stderr):
            subprocess.run(cmd + ["-map", "0:a:0", "-t", "60", "-ac", "1", "-ar",
                "48000", "-f", "s16le", str(audio)], check=True)
        else:
            audio.touch()
        with audio.open("rb") as pcm:
            for i in range(count):
                jpeg = (path / f"{i}.jpg").read_bytes()
                if len(jpeg) > FRAME:
                    raise ValueError("Encoded frame exceeds the Blood decoder limit")
                data = struct.pack("<4sII", b"BMF2", i, count)
                data += pcm.read(AUDIO).ljust(AUDIO, b"\0") + jpeg
                (out / f"{i}.bmf").write_bytes(data)
        out.rename(target)
    print(f"Prepared {count} frames in {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path)
    parser.add_argument("video_id")
    parser.add_argument("clips_directory", type=pathlib.Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    prepare(args.source, args.video_id, args.clips_directory, args.ffmpeg)
