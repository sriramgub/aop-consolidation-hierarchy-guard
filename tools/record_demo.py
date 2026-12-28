"""Record deterministic CLI demo video (MP4 + GIF) and manifest under docs/demo/."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = ROOT / "docs" / "demo"


def _run_cmd(args: list[str]) -> tuple[int, str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src")
    proc = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, check=False)
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def _render_frame(title: str, command: str, output: str, exit_code: int) -> Image.Image:
    img = Image.new("RGB", (1120, 620), (22, 31, 24))
    draw = ImageDraw.Draw(img)

    try:
        f_head = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        f_mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 16)
    except OSError:
        f_head = ImageFont.load_default()
        f_mono = ImageFont.load_default()

    draw.rectangle([(0, 0), (1120, 56)], fill=(34, 48, 37))
    draw.ellipse([(20, 20), (34, 34)], fill=(208, 122, 108))
    draw.ellipse([(44, 20), (58, 34)], fill=(216, 205, 168))
    draw.ellipse([(68, 20), (82, 34)], fill=(143, 168, 118))
    draw.text((104, 16), title, fill=(238, 245, 234), font=f_head)

    draw.text((28, 76), f"$ {command}", fill=(176, 214, 162), font=f_mono)

    y = 114
    for line in output.splitlines()[:22]:
        draw.text((28, y), line[:102], fill=(232, 240, 230), font=f_mono)
        y += 21

    badge_col = (186, 86, 72) if exit_code != 0 else (72, 134, 92)
    draw.rounded_rectangle([(28, 566), (220, 598)], radius=8, fill=badge_col)
    draw.text((44, 573), f"exit code: {exit_code}", fill=(247, 250, 245), font=f_mono)
    return img


def main() -> int:
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    steps = [
        (
            "Step 1/4: Raw AOP Consolidation Policy Gate",
            "python3 -m aop_guard audit",
            ["python3", "-m", "aop_guard", "audit"],
        ),
        (
            "Step 2/4: Hierarchy, Sign & IC Fault Diagnostics",
            "python3 -m aop_guard hierarchy",
            ["python3", "-m", "aop_guard", "hierarchy"],
        ),
        (
            "Step 3/4: Remediated Canonical Consolidation",
            "python3 -m aop_guard audit --mode remediated",
            ["python3", "-m", "aop_guard", "audit", "--mode", "remediated"],
        ),
        (
            "Step 4/4: Multi-Entity FX Translation Bridge",
            "python3 -m aop_guard fx-bridge",
            ["python3", "-m", "aop_guard", "fx-bridge"],
        ),
    ]

    manifest_steps = []
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        frame_idx = 0
        for title, cmd_str, cmd_args in steps:
            rc, out = _run_cmd(cmd_args)
            frame = _render_frame(title, cmd_str, out, rc)
            for _ in range(3):
                frame_idx += 1
                frame.save(tmp / f"frame_{frame_idx:03d}.png")
            manifest_steps.append({"title": title, "command": cmd_str, "exit_code": rc})

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                "1",
                "-i",
                str(tmp / "frame_%03d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(DEMO_DIR / "demo.mp4"),
            ],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                "1",
                "-i",
                str(tmp / "frame_%03d.png"),
                "-vf",
                "scale=800:-1:flags=lanczos",
                str(DEMO_DIR / "demo.gif"),
            ],
            check=True,
            capture_output=True,
        )

    manifest = {"frames": frame_idx, "steps": manifest_steps}
    (DEMO_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("Recorded docs/demo/demo.mp4, demo.gif, and manifest.json.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
