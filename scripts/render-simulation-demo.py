"""Render a kinematic joint preview, not a contact-validated grasping task.

Dependencies: mujoco, numpy, imageio-ffmpeg.
Usage: python scripts/render-simulation-demo.py --model /path/to/rs_grasp_scene.xml --output /tmp/simulation.mp4
"""
import argparse
from pathlib import Path
import mujoco
import numpy as np
import imageio_ffmpeg

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--model',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
model=mujoco.MjModel.from_xml_path(str(args.model.resolve()))
data=mujoco.MjData(model)
camera=mujoco.MjvCamera()
camera.lookat[:]=[.21,-.03,.26]
camera.distance=1.2
camera.azimuth=110
camera.elevation=-24
renderer=mujoco.Renderer(model,height=350,width=560)
options=mujoco.MjvOption()
options.geomgroup[3]=0
writer=imageio_ffmpeg.write_frames(str(args.output),(560,350),fps=12,codec='libx264',pix_fmt_in='rgb24',pix_fmt_out='yuv420p',macro_block_size=2)
writer.send(None)
for index in range(96):
    phase=2*np.pi*index/96
    joints=[.22*np.sin(phase),.25+.10*np.sin(phase),.5+.15*np.sin(phase+.6),0,-.25+.1*np.sin(phase),0]
    for name,value in zip([f'joint{i}' for i in range(1,7)],joints):
        data.qpos[model.joint(name).qposadr[0]]=value
    for name in ['joint_left','joint_right']:
        data.qpos[model.joint(name).qposadr[0]]=.015+.008*(1+np.sin(phase))
    mujoco.mj_forward(model,data)
    renderer.update_scene(data,camera=camera,scene_option=options)
    frame=renderer.render()
    writer.send(frame)
writer.close()
renderer.close()
print('Rendered 8-second kinematic joint preview from project MuJoCo model.')
