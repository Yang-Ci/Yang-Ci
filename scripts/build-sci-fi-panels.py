"""Build lightweight, self-contained SVG navigation cards and a concept diagram."""
from pathlib import Path
import html
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / 'assets'

def text(x, y, value, size, color, **attrs):
    extra=' '.join(f'{key.replace("_", "-")}="{value}"' for key,value in attrs.items())
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{html.escape(value)}</text>'

def document(width,height,body,title):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title"><title id="title">{html.escape(title)}</title><g font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif">{body}</g></svg>'''

def save(name,content):
    ET.fromstring(content)
    (ROOT/name).write_text(content)
    print(name,len(content.encode()),'bytes')

modules=[
    ('simulation','01','数字孪生','物理仿真与运动控制','MuJoCo / ROS 2','打开仿真 →'),
    ('vision','02','视觉抓取','从识别到真实抓取','RGB-D / Visual Grasp','查看教程 →'),
    ('bimanual','03','双臂协作','遥操作与机器人学习','LeRobot / Teleoperation','探索协作 →'),
]
for dark in [False,True]:
    suffix='dark' if dark else 'light'
    bg='#0b1321' if dark else '#f3f8fe'
    border='#223c54' if dark else '#c7dce9'
    fg='#e8f3ff' if dark else '#1a3045'
    muted='#91a7bd' if dark else '#4e6b83'
    accents=['#58d5e8','#74a7ff','#bb9dff'] if dark else ['#087e98','#3866bb','#7852c2']
    for index,(name,number,title,summary,stack,cta) in enumerate(modules):
        accent=accents[index]
        body=f'<rect x="1" y="1" width="518" height="308" rx="18" fill="{bg}" stroke="{border}"/>'
        body+=f'<path d="M24 52V24H52M468 24h28v28M24 258v28h28M468 286h28v-28" fill="none" stroke="{accent}" opacity=".5"/>'
        body+=text(38,46,'MODULE / '+number,17,accent,letter_spacing='3',font_family='monospace')
        body+=text(36,99,title,36,fg,font_weight='700')
        body+=text(38,149,summary,24,muted)
        body+=text(38,187,stack,22,muted)
        body+=f'<path d="M38 216h260" stroke="{border}"/>'
        body+=text(38,265,cta,23,accent)
        if index==0:
            body+=f'''<g fill="none" stroke="{accent}" stroke-width="2" opacity=".85"><path d="M410 100l65 38v75l-65 38-65-38v-75zM345 138l65 38 65-38M410 176v75"/><path d="M410 100v76" stroke-dasharray="3 7"/><path d="M345 176l65 38 65-38" stroke-dasharray="5 10" opacity=".6"><animate attributeName="stroke-dashoffset" values="0;-30" dur="5s" repeatCount="indefinite"/></path></g><ellipse cx="410" cy="260" rx="65" ry="9" fill="{accent}" opacity=".08"><animate attributeName="opacity" values=".05;.18;.05" dur="5s" repeatCount="indefinite"/></ellipse>'''
        elif index==1:
            body+=f'''<g transform="translate(410 176)" fill="none" stroke="{accent}"><circle r="73" opacity=".22"/><circle r="51" stroke-dasharray="3 7" opacity=".45"/><path d="M-25-38h-15v15M25-38h15v15M-40 23v15h15M40 23v15h-15" stroke-width="3"/><path d="M0-17l17 17L0 17-17 0z" fill="{accent}" fill-opacity=".12"/><g><path d="M0 0V-70A70 70 0 0 1 60.6-35Z" fill="{accent}" opacity=".1" stroke="none"/><path d="M0 0V-70" opacity=".8"/><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="10s" repeatCount="indefinite"/></g></g>'''
        else:
            body+=f'''<g fill="none" stroke-width="2"><circle cx="383" cy="176" r="48" stroke="{accent}" stroke-dasharray="40 13 4 13"><animateTransform attributeName="transform" type="rotate" from="0 383 176" to="360 383 176" dur="18s" repeatCount="indefinite"/></circle><circle cx="438" cy="176" r="48" stroke="{accents[0]}" stroke-dasharray="40 13 4 13"><animateTransform attributeName="transform" type="rotate" from="360 438 176" to="0 438 176" dur="18s" repeatCount="indefinite"/></circle><path d="M383 176h55" stroke="{accent}" opacity=".45"/></g><circle r="4" fill="{accent}"><animateMotion path="M383 176L438 176L383 176" dur="4s" repeatCount="indefinite"/></circle>'''
        save(f'mission-{name}-{suffix}.svg',document(520,310,body,f'{title}：{summary}，{cta}'))

    nodes=[('PERCEPTION','感知','RGB-D / 视觉识别'),('PLANNING','规划','IK / 轨迹规划'),('CONTROL','控制','ROS 2 / CAN'),('EXECUTION','执行','Robot / MuJoCo')]
    colors=[accents[0],accents[1],accents[2],'#c7d746' if dark else '#6b7f14']
    for mobile in [False,True]:
        width,height=(600,520) if mobile else (1280,310)
        positions=[(32,52),(318,52),(318,292),(32,292)] if mobile else [(30,86),(350,86),(670,86),(990,86)]
        w,h=(250,170) if mobile else (260,160)
        body=f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="18" fill="{bg}" stroke="{border}"/>'
        body+=text(28,32,'ROBOTICS / SIGNAL FLOW',16,muted,letter_spacing='3',font_family='monospace')
        if mobile:
            routes=['M282 137H318','M443 222V292','M318 377H282','M157 292V222']
        else:
            routes=['M290 166H350','M610 166H670','M930 166H990','M1120 246V278H160V246']
        for index,route in enumerate(routes):
            body+=f'<path d="{route}" fill="none" stroke="{border}" stroke-width="2" stroke-dasharray="4 7"/>'
            body+=f'<circle r="4" fill="{colors[index]}"><animateMotion path="{route}" dur="{3 if index<3 else 7}s" begin="-{index}s" repeatCount="indefinite"/></circle>'
        for index,((english,chinese,description),(x,y)) in enumerate(zip(nodes,positions)):
            body+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{bg}" stroke="{colors[index]}" stroke-opacity=".45"/>'
            body+=text(x+20,y+31,english,16,colors[index],letter_spacing='2',font_family='monospace')
            body+=text(x+20,y+80,chinese,35,fg,font_weight='700')
            body+=text(x+20,y+121,description,21,muted)
            body+=f'<path d="M{x+w-38} {y+18}h18v18" fill="none" stroke="{colors[index]}" opacity=".7"/>'
        body+=text(width-28,height-18,'DEVELOPMENT CONCEPT',13,muted,text_anchor='end',letter_spacing='2',font_family='monospace')
        name=f'robotics-signal-flow-{"mobile-" if mobile else ""}{suffix}.svg'
        save(name,document(width,height,body,'机器人开发链路示意：感知、规划、控制、执行。光点动画为流程示意。'))
