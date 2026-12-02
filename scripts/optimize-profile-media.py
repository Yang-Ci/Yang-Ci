"""Compress existing profile media without changing its footage or loop duration.

Requires ffmpeg with libwebp_anim, or the imageio-ffmpeg package.
"""
from pathlib import Path
import argparse
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--ffmpeg', default=shutil.which('ffmpeg'))
parser.add_argument('--font', type=Path)
args = parser.parse_args()
if not args.ffmpeg:
    import imageio_ffmpeg
    args.ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
font = args.font or next((p for p in [Path('/System/Library/Fonts/Supplemental/Arial.ttf'), Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')] if p.exists()), None)
if font is None:
    parser.error('Pass --font with the path to a TrueType font')

def convert(source, output, extra):
    subprocess.run([args.ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(ROOT / source), *extra, str(ROOT / output)], check=True)
    print(output, (ROOT / output).stat().st_size, 'bytes')

convert('assets/profile-banner-v2.png', 'assets/profile-banner-background.webp', [
    '-vf', 'scale=1440:-2:flags=lanczos', '-frames:v', '1', '-c:v', 'libwebp', '-quality', '86', '-compression_level', '6',
])
for name, label in [('simulation', 'SIMULATION  /  MuJoCo'), ('real-grasp', 'REAL ROBOT  /  Visual grasping')]:
    convert(f'assets/demo-{name}.gif', f'assets/demo-{name}-lite.webp', [
        '-vf', f"fps=8,scale=480:300:flags=lanczos,pad=480:340:0:40:color=0x0d1117,drawtext=fontfile='{font.as_posix()}':text='{label}':x=14:y=11:fontsize=17:fontcolor=0x58d5e8",
        '-c:v', 'libwebp_anim', '-quality', '70', '-compression_level', '6', '-loop', '0', '-an',
    ])
