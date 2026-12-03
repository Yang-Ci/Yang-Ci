"""Polish existing concept panels and section labels; preserve all profile content."""
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
NS='http://www.w3.org/2000/svg'
ET.register_namespace('',NS)
def tag(name):return f'{{{NS}}}{name}'

for dark in [False,True]:
    for mobile in [False,True]:
        suffix=('mobile-' if mobile else '')+('dark' if dark else 'light')
        source=ROOT/f'assets/robotics-signal-flow-{suffix}.svg'
        tree=ET.parse(source);root=tree.getroot();group=root.find(tag('g'))
        definitions=ET.Element(tag('defs'))
        pattern=ET.SubElement(definitions,tag('pattern'),{'id':'lab-grid','width':'24','height':'24','patternUnits':'userSpaceOnUse'})
        ET.SubElement(pattern,tag('path'),{'d':'M24 0H0V24','fill':'none','stroke':'#426783' if dark else '#9fc1d5','stroke-width':'.6'})
        root.insert(0,definitions)
        background=group.find(tag('rect'))
        grid=ET.Element(tag('rect'),{'x':'1','y':'1','width':background.get('width'),'height':background.get('height'),'rx':'18','fill':'url(#lab-grid)','opacity':'.18' if dark else '.22'})
        group.insert(1,grid)
        replacements={'#74a7ff':'#76bdcf','#bb9dff':'#61a6b7','#3866bb':'#1b8198','#7852c2':'#3a7a8b'}
        for element in root.iter():
            for attribute in ['fill','stroke']:
                if element.get(attribute) in replacements:element.set(attribute,replacements[element.get(attribute)])
        # One consistent accent line complements the existing title and outline.
        for rect in list(group.findall(tag('rect')))[2:]:
            if rect.get('rx')!='12':continue
            x=float(rect.get('x'));y=float(rect.get('y'))
            ET.SubElement(group,tag('path'),{'d':f'M{x+20:g} {y+144:g}h42','fill':'none','stroke':'#58d5e8' if dark else '#087e98','stroke-width':'2','opacity':'.5'})
        output=ROOT/f'assets/robotics-signal-flow-lab-{suffix}.svg'
        tree.write(output,encoding='unicode')
        print(output.name,output.stat().st_size,'bytes')
