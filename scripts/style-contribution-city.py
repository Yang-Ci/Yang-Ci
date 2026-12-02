"""Style generated SVGs while preserving contribution geometry and all statistics."""
from pathlib import Path
import argparse
import copy
import re
import xml.etree.ElementTree as ET

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
def tag(name): return f'{{{NS}}}{name}'
def add(parent, name, **attributes): return ET.SubElement(parent, tag(name), attributes)

def style_city(path):
    root = ET.parse(path).getroot()
    if root.get('data-city-style') == 'holographic-v2': return
    dark = path.stem.endswith('-dark')
    root.set('data-city-style', 'holographic-v2')
    root.set('role', 'img')
    root.set('aria-label', 'Yang-Ci 3D contribution city with looping building growth and flowing lights')
    groups = root.findall(tag('g'))
    city, radar, languages, footer = groups
    definitions = ET.Element(tag('defs'))
    root.insert(0, definitions)
    gradient = add(definitions, 'linearGradient', id='city-background', x1='0', y1='0', x2='1', y2='1')
    for offset, color in [('0', '#101a2d' if dark else '#f4f9ff'), ('1', '#080e19' if dark else '#ffffff')]:
        add(gradient, 'stop', offset=offset, **{'stop-color':color})
    halo = add(definitions, 'radialGradient', id='city-halo')
    add(halo, 'stop', offset='0', **{'stop-color':'#1e879b' if dark else '#a6dce8','stop-opacity':'.23'})
    add(halo, 'stop', offset='1', **{'stop-color':'#1e879b','stop-opacity':'0'})
    pattern = add(definitions, 'pattern', id='city-windows', width='6', height='8', patternUnits='userSpaceOnUse')
    add(pattern, 'rect', x='2', y='2', width='1.3', height='2.2', fill='#f7e6a0' if dark else '#ffffff')
    glow = add(definitions, 'filter', id='city-glow', x='-80%', y='-80%', width='260%', height='260%')
    add(glow, 'feGaussianBlur', stdDeviation='1.5', result='blur')
    merge=add(glow,'feMerge')
    add(merge,'feMergeNode',**{'in':'blur'});add(merge,'feMergeNode',**{'in':'SourceGraphic'})
    background = root.find(tag('rect'))
    background.set('fill','url(#city-background)'); background.attrib.pop('class',None)
    background.set('rx','20')
    halo_rect=ET.Element(tag('rect'),{'width':'1280','height':'850','fill':'url(#city-halo)','rx':'20'})
    root.insert(list(root).index(background)+1,halo_rect)
    style=root.find(tag('style'))
    style.text += '''
.cont-top-0 { stroke: #29445b; stroke-width: .35; }
.cont-top-1, .cont-top-2, .cont-top-3, .cont-top-4 { stroke: #97eff5; stroke-opacity: .3; stroke-width: .6; }
'''
    # Freeze the auxiliary charts at their true values; animate only the city.
    for parent in [radar,languages]:
        for element in parent.iter():
            for child in list(element):
                if child.tag in (tag('animate'),tag('animateTransform')): element.remove(child)
    # A decorative scanner sits behind the real radar data.
    sweep = ET.Element(tag('g'), {'data-decoration':'radar-sweep'})
    radar.insert(0, sweep)
    cyan = '#58d5e8' if dark else '#087e98'
    add(sweep,'circle',r='168',fill='none',stroke=cyan,opacity='.18',**{'stroke-width':'1','stroke-dasharray':'3 8'})
    rotor = add(sweep,'g')
    add(rotor,'path',d='M0 0L0 -162A162 162 0 0 1 140.3 -81Z',fill=cyan,opacity='.08')
    add(rotor,'path',d='M0 0V-162',fill='none',stroke=cyan,opacity='.4',**{'stroke-width':'1.5'})
    add(rotor,'circle',cx='0',cy='-162',r='3',fill=cyan,opacity='.8')
    add(rotor,'animateTransform',attributeName='transform',type='rotate',**{'from':'0','to':'360','dur':'12s','repeatCount':'indefinite'})
    background.set('stroke',cyan)
    background.set('stroke-opacity','.22')
    background.set('stroke-width','1')
    for index, building in enumerate(list(city)):
        animations = list(building.iter(tag('animate'))) + list(building.iter(tag('animateTransform')))
        for animation in animations:
            initial, final = animation.get('values').split(';')[:2]
            animation.set('values',f'{initial};{final};{final};{initial}')
            animation.set('keyTimes','0;.18;.88;1')
            animation.set('dur','16s')
            animation.set('repeatCount','indefinite')
            animation.set('begin',f'-{(index // 7) * .018:.3f}s')
        for face in list(building.findall(tag('rect'))):
            match=re.search(r'cont-(left|right)-(\d)',face.get('class',''))
            if match and int(match.group(2))>=2:
                windows=copy.deepcopy(face)
                windows.attrib.pop('class',None)
                windows.set('fill','url(#city-windows)')
                windows.set('opacity','.55' if dark else '.35')
                add(windows,'animate',attributeName='opacity',values='.2;.65;.35;.2',dur=f'{3+index%4}s',begin=f'-{index%11/3:.2f}s',repeatCount='indefinite')
                building.append(windows)
    # A moving point follows the ground-level avenue, independent of the data.
    flow=add(root,'g',opacity='.8')
    route='M 28 232 L 1100 851 M 145 164 L 1215 782'
    for delay in ['0s','-5s','-10s']:
        dot=add(flow,'circle',r='3',fill='#58d5e8' if dark else '#087e98',filter='url(#city-glow)')
        add(dot,'animateMotion',path=route,dur='15s',begin=delay,repeatCount='indefinite')
    heading=add(root,'g')
    label=add(heading,'text',x='40',y='54',fill='#58d5e8' if dark else '#087e98',**{'font-size':'16','letter-spacing':'4','font-weight':'700'})
    label.text='CONTRIBUTION CITY'
    subtitle=add(heading,'text',x='40',y='87',fill='#95a6bf' if dark else '#57606a',**{'font-size':'17'})
    subtitle.text='Yang-Ci / Every commit builds something.'
    status=add(heading,'circle',cx='1234',cy='66',r='4',fill='#c7d746' if dark else '#6b7f14')
    add(status,'animate',attributeName='opacity',values='.3;1;.3',dur='3s',repeatCount='indefinite')
    # Keep the existing date range, but align it with the new header.
    for element in footer.findall(tag('text')):
        if re.fullmatch(r'\d{4}-\d\d-\d\d / \d{4}-\d\d-\d\d',element.text or ''):
            element.set('x','1240');element.set('y','32');element.set('font-size','14')
    root.set('data-animated-buildings',str(sum(bool(g.findall(tag('animateTransform'))) for g in city)))
    ET.ElementTree(root).write(path,encoding='unicode',xml_declaration=False)
    print(f'Styled {path.name}: {root.get("data-animated-buildings")} looping buildings')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    arguments=parser.parse_args()
    for filename in ['city-hud.svg','city-hud-dark.svg']:
        style_city(arguments.directory/filename)
