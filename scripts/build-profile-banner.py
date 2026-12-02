"""Build the self-contained animated header from the optimized product banner."""
from pathlib import Path
import base64
import html
import unicodedata
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
image = base64.b64encode((ROOT / 'assets/profile-banner-background.webp').read_bytes()).decode()
lines = ['你好，我是 Yang-Ci', '机器人与 AI 应用开发者', 'ROS 2 · MuJoCo · 机械臂', '让机器理解并改变世界']
animations = []
for index, line in enumerate(lines):
    start = index * 6
    advances = [44 if unicodedata.east_asian_width(char) in ('W', 'F') else 26.4 for char in line]
    widths = [0]
    for advance in advances:
        widths.append(widths[-1] + advance)
    frames = [(0, 0), ((start + .4) / 24, 0)]
    frames += [((start + .4 + 1.5 * k / len(line)) / 24, widths[k]) for k in range(1, len(line) + 1)]
    frames += [((start + 4.6) / 24, widths[-1])]
    frames += [((start + 4.6 + .8 * k / len(line)) / 24, widths[-1-k]) for k in range(1, len(line) + 1)]
    frames += [(1, 0)]
    times = ';'.join(f'{time:.6f}' for time, _ in frames)
    values = ';'.join(f'{width:.1f}' for _, width in frames)
    cursor = ';'.join(f'{130 + width:.1f}' for _, width in frames)
    active = ';'.join(f'{time:.6f}' for time in (0, (start+.35)/24, (start+5.4)/24, (start+5.5)/24, 1))
    animations.append(f'''<g opacity="{1 if index == 0 else 0}"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="{active}" calcMode="discrete" dur="24s" repeatCount="indefinite"/><defs><clipPath id="line-{index}"><rect x="130" y="420" width="0" height="80"><animate attributeName="width" values="{values}" keyTimes="{times}" calcMode="discrete" dur="24s" repeatCount="indefinite"/></rect></clipPath></defs>
<text x="130" y="476" fill="#58d5e8" font-family="monospace, sans-serif" font-size="44" textLength="{widths[-1]:.1f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#line-{index})">{html.escape(line)}</text>
<g opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="{active}" calcMode="discrete" dur="24s" repeatCount="indefinite"/><rect x="130" y="431" width="4" height="53" fill="#c7d746"><animate attributeName="x" values="{cursor}" keyTimes="{times}" calcMode="discrete" dur="24s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect></g></g>''')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="2172" height="724" viewBox="0 0 2172 724" role="img" aria-labelledby="title description">
<title id="title">Yang-Ci · Robotics / AI</title>
<desc id="description">循环打字介绍：你好，我是 Yang-Ci；机器人与 AI 应用开发者；ROS 2、MuJoCo、机械臂；让机器理解并改变世界。右侧为 reBot 机械臂。</desc>
<defs><linearGradient id="cover" gradientUnits="userSpaceOnUse" x1="980" x2="1180"><stop stop-color="#071116"/><stop offset="1" stop-color="#071116" stop-opacity="0"/></linearGradient></defs>
<image width="2172" height="724" href="data:image/webp;base64,{image}"/>
<rect width="1180" height="724" fill="url(#cover)"/>
<text x="130" y="174" fill="#58d5e8" font-family="monospace" font-size="38" letter-spacing="6">ROBOTICS / AI</text>
<text x="120" y="361" fill="#f0f6fc" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Arial, sans-serif" font-size="180" font-weight="700" letter-spacing="-7">Yang-Ci</text>
{''.join(animations)}
<text x="130" y="603" fill="#a6b3be" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Arial, sans-serif" font-size="34">ROS 2   /   MuJoCo   /   Embodied AI</text>
</svg>
'''
ET.fromstring(svg)
output = ROOT / 'assets/profile-banner-animated-v3.svg'
output.write_text(svg)
print(f'Built {output.name}: {len(svg):,} characters, {len(lines)} animated introductions')

# A portrait layout keeps the name, introduction and robot readable on phones.
mobile = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="1180" viewBox="0 0 1180 1180" role="img" aria-labelledby="title description">
<title id="title">Yang-Ci · Robotics / AI</title>
<desc id="description">手机版：上方为 Yang-Ci 的循环打字介绍，下方为 reBot 机械臂图片。</desc>
<rect width="1180" height="1180" fill="#071116"/>
<image x="-1030" y="460" width="2172" height="724" href="data:image/webp;base64,{image}"/>
<g transform="translate(0 -50) scale(.92)">
<text x="130" y="174" fill="#58d5e8" font-family="monospace" font-size="38" letter-spacing="6">ROBOTICS / AI</text>
<text x="120" y="361" fill="#f0f6fc" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Arial, sans-serif" font-size="180" font-weight="700" letter-spacing="-7">Yang-Ci</text>
{''.join(animations)}
</g>
</svg>
'''
ET.fromstring(mobile)
mobile_output = ROOT / 'assets/profile-banner-mobile-v3.svg'
mobile_output.write_text(mobile)
print(f'Built {mobile_output.name}: {len(mobile):,} characters')
