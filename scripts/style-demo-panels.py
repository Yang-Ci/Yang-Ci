"""Give existing demo footage matching lightweight lab frames."""
from pathlib import Path
import argparse,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--ffmpeg',default=shutil.which('ffmpeg'))
p.add_argument('--font',type=Path)
a=p.parse_args()
if not a.ffmpeg:
    import imageio_ffmpeg
    a.ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
font=a.font or next((x for x in [Path('/System/Library/Fonts/Supplemental/Arial.ttf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')] if x.exists()),None)
if font is None:p.error('Pass --font with a TrueType font path')
for name,label,action in [('simulation','01 / SIMULATION - MuJoCo','OPEN INTERACTIVE SIMULATION >'),('real-grasp','02 / REAL ROBOT - Visual grasping','READ THE GRASPING GUIDE >')]:
    vf=f"fps=8,scale=480:300:flags=lanczos,pad=480:368:0:40:color=0x0b1321,drawbox=x=0:y=0:w=iw:h=ih:color=0x223c54:t=1,drawbox=x=12:y=9:w=3:h=22:color=0x58d5e8:t=fill,drawtext=fontfile='{font.as_posix()}':text='{label}':x=24:y=12:fontsize=16:fontcolor=0x58d5e8,drawtext=fontfile='{font.as_posix()}':text='{action}':x=14:y=348:fontsize=11:fontcolor=0x91a7bd"
    output=ROOT/f'assets/demo-{name}-lab.webp'
    subprocess.run([a.ffmpeg,'-hide_banner','-loglevel','error','-y','-i',str(ROOT/f'assets/demo-{name}.gif'),'-vf',vf,'-c:v','libwebp_anim','-quality','70','-compression_level','6','-loop','0','-an',str(output)],check=True)
    print(output.name,output.stat().st_size,'bytes')
