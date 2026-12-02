"""Build a decorative deep-space footer linking only to public GitHub pages."""
from pathlib import Path
import random
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]/'assets'
for dark in [False,True]:
    for mobile in [False,True]:
        width,height=(640,490) if mobile else (1280,310)
        cyan='#58d5e8' if dark else '#087e98';fg='#e8f3ff' if dark else '#1a3045';muted='#91a7bd' if dark else '#4e6b83';border='#223c54' if dark else '#c7dce9'
        bg1,bg2=('#101d32','#080f1a') if dark else ('#eaf4fc','#ffffff')
        body=f'''<defs><linearGradient id="space"><stop stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient><radialGradient id="halo"><stop stop-color="{cyan}" stop-opacity=".16"/><stop offset="1" stop-color="{cyan}" stop-opacity="0"/></radialGradient></defs><rect x="1" y="1" width="{width-2}" height="{height-2}" rx="18" fill="url(#space)" stroke="{border}"/>'''
        rng=random.Random(42)
        for i in range(25):
            x=rng.randint(16,width-16);y=rng.randint(16,height-16)
            body+=f'<circle cx="{x}" cy="{y}" r="{1+i%2*.4}" fill="{cyan}" opacity=".18">'
            if i%3==0:body+=f'<animate attributeName="opacity" values=".08;.35;.08" dur="{4+i%5}s" begin="-{i%7}s" repeatCount="indefinite"/>'
            body+='</circle>'
        cx,cy,radius=(320,357,95) if mobile else (1030,158,114)
        body+=f'<circle cx="{cx}" cy="{cy}" r="{radius+42}" fill="url(#halo)"/>'
        for offset in [0,-2,-4]:
            body+=f'<circle cx="{cx}" cy="{cy}" r="24" stroke="{cyan}" stroke-width="1.5" fill="none" opacity=".5"><animate attributeName="r" values="24;{radius}" dur="6s" begin="{offset}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".55;0" dur="6s" begin="{offset}s" repeatCount="indefinite"/></circle>'
        body+=f'<circle cx="{cx}" cy="{cy}" r="7" fill="{cyan}"/><path d="M{cx-18} {cy}h36M{cx} {cy-18}v36" fill="none" stroke="{cyan}" opacity=".5"/>'
        if mobile:
            body+=f'<text x="30" y="46" font-size="18" fill="{cyan}" letter-spacing="3">DEEP SPACE / PUBLIC CHANNEL</text><text x="30" y="110" font-size="39" fill="{fg}">Connect with</text><text x="28" y="170" font-size="54" font-weight="700" fill="{fg}">Yang-Ci</text><text x="30" y="219" font-size="24" fill="{muted}">Robotics · AI · Open Source</text><text x="320" y="468" font-size="17" fill="{cyan}" text-anchor="middle" letter-spacing="2">GITHUB / YANG-CI →</text>'
        else:
            body+=f'<text x="40" y="55" font-size="18" fill="{cyan}" letter-spacing="4">DEEP SPACE / PUBLIC CHANNEL</text><text x="38" y="126" font-size="44" font-weight="700" fill="{fg}">Connect with Yang-Ci</text><text x="40" y="181" font-size="25" fill="{muted}">Robotics · AI · Open Source</text><text x="40" y="258" font-size="20" fill="{cyan}" letter-spacing="2">GITHUB / YANG-CI →</text>'
        body+=f'<path d="M18 66V18h48M{width-66} {height-18}h48v-48" fill="none" stroke="{cyan}" opacity=".4"/>'
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title"><title id="title">深空通讯站：通过公开 GitHub 主页关注 Yang-Ci，探索机器人与 AI 项目。信号波与星光为装饰动画。</title><g font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif">{body}</g></svg>'
        ET.fromstring(svg)
        name=f'comms-station-{"mobile-" if mobile else ""}{"dark" if dark else "light"}.svg'
        (ROOT/name).write_text(svg)
        print(name,len(svg.encode()),'bytes')
