"""Render real, public GitHub activity as a themed engineering journal.

Only /users/{username}/events/public is used. Published metadata is public.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse
import html
import json
import os
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET

ZONE=ZoneInfo('Asia/Shanghai')

def get_json(path):
    headers={'Accept':'application/vnd.github+json','User-Agent':'Yang-Ci-profile-journal','X-GitHub-Api-Version':'2022-11-28'}
    if os.environ.get('GITHUB_TOKEN'):headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com/'+path,headers=headers),timeout=30) as response:
        return json.load(response)

def records_from(events, username):
    records=[];seen=set()
    events=sorted(events,key=lambda e:e.get('created_at',''),reverse=True)
    for event in events:
        if event.get('public') is not True:continue
        repo=event.get('repo',{}).get('name','')
        if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo):continue
        if repo.lower()==f'{username}/{username}'.lower():continue
        payload=event.get('payload',{})
        kind=event.get('type')
        if kind=='PullRequestEvent':
            action=payload.get('action','')
            if action not in ('opened','merged','closed','reopened'):continue
            number=payload.get('number') or payload.get('pull_request',{}).get('number')
            if not isinstance(number,int):continue
            key=(repo,'pr',number)
            if key in seen:continue
            pr=get_json(f'repos/{repo}/pulls/{number}')
            title=pr.get('title','')
            # Keep the historical event's action; do not infer old state from current PR state.
            label='MERGED' if action=='merged' or (action=='closed' and payload.get('pull_request',{}).get('merged')) else action.upper()
            url=f'https://github.com/{repo}/pull/{number}'
            reference=f'PR #{number}'
        elif kind=='PushEvent':
            head=payload.get('head')
            if not isinstance(head,str) or not re.fullmatch(r'[0-9a-f]{40}',head):continue
            key=(repo,'commit',head)
            if key in seen:continue
            commit=get_json(f'repos/{repo}/commits/{head}')
            title=commit.get('commit',{}).get('message','').split('\n')[0]
            label='PUSH';reference=head[:7];url=f'https://github.com/{repo}/commit/{head}'
        else:continue
        if not title:continue
        seen.add(key)
        records.append({'event_id':event['id'],'created_at':event['created_at'],'type':label,'title':title,'repository':repo,'reference':reference,'url':url})
        if len(records)==4:break
    return records

def fit_lines(value,limit):
    lines=[]
    while value:
        size=0;cut=0
        for i,char in enumerate(value):
            size+=2 if unicodedata.east_asian_width(char) in ('W','F') else 1
            if size>limit:break
            cut=i+1
        if cut==len(value):lines.append(value);break
        space=value.rfind(' ',0,cut+1)
        if space>cut//2:cut=space
        lines.append(value[:cut].rstrip())
        value=value[cut:].lstrip()
    return lines or ['']

def text(x,y,value,size,color,**attributes):
    extras=' '.join(f'{key.replace("_","-")}="{html.escape(str(value))}"' for key,value in attributes.items())
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extras}>{html.escape(value)}</text>'

def render(records,username,updated,dark,mobile):
    width=640 if mobile else 1280
    bg='#0b1321' if dark else '#f3f8fe';fg='#e8f3ff' if dark else '#1a3045';muted='#91a7bd' if dark else '#4e6b83';border='#223c54' if dark else '#c7dce9';cyan='#58d5e8' if dark else '#087e98'
    position=116 if mobile else 114
    rows=''
    for i,record in enumerate(records):
        date=datetime.fromisoformat(record['created_at'].replace('Z','+00:00')).astimezone(ZONE).strftime('%m-%d %H:%M')
        title_lines=fit_lines(record['title'],36 if mobile else 68)
        label=record['type'];accent=('#c7d746' if dark else '#6b7f14') if label=='MERGED' else cyan
        row=''
        row+=text(28 if mobile else 36,position,date,19,muted,font_family='monospace')
        row+=text(258 if mobile else 226,position,label,18,accent,letter_spacing='2',font_family='monospace')
        yy=position+38
        for line in title_lines:
            row+=text(28 if mobile else 226,yy,line,26 if mobile else 25,fg)
            yy+=34
        repo_lines=fit_lines(record['repository']+' / '+record['reference'],42 if mobile else 92)
        for line in repo_lines:
            row+=text(28 if mobile else 226,yy,line,18 if mobile else 20,muted,font_family='monospace')
            yy+=27
        row+=f'<path d="M28 {yy-5}H{width-28}" stroke="{border}"/>'
        # Reveal each real log entry; keep a readable static fallback.
        rows+=f'<g><title>{html.escape(record["title"]+" / "+record["url"])}</title><animate attributeName="opacity" values="0;1;1;1" keyTimes="0;{.08+i*.05:.2f};.94;1" dur="20s" repeatCount="indefinite"/>{row}</g>'
        position=yy+38
    if not records:
        rows+=text(30,146,'No recent public engineering activity.',24,muted)
        position=210
    height=position+30
    body=f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="18" fill="{bg}" stroke="{border}"/>'
    body+=f'<path d="M1 58H{width-1}" stroke="{border}"/>'
    for i,color in enumerate(['#f17583','#e6c56b','#58d5e8']):body+=f'<circle cx="{28+i*22}" cy="30" r="5" fill="{color}" opacity=".85"/>'
    body+=text(110,36,'STARSHIP / ENGINEERING LOG',17 if mobile else 22,cyan,font_family='monospace',letter_spacing='1')
    body+=rows
    body+=text(28,height-16,updated.strftime('UPDATED %m-%d %H:%M / UTC+8'),15,muted,font_family='monospace')
    body+=f'<rect x="{width-47}" y="{height-34}" width="3" height="18" fill="{cyan}"><animate attributeName="opacity" values="1;0;1" dur="1.2s" repeatCount="indefinite"/></rect>'
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title"><title id="title">{html.escape(username)} 星舰工程日志：最近公开 GitHub 活动，时间为 UTC+8</title><g font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif">{body}</g></svg>'
    ET.fromstring(svg)
    return svg

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--username',default=os.environ.get('GITHUB_USER','Yang-Ci'))
    parser.add_argument('--output',type=Path,default=Path('dist/engineering-log'))
    args=parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9-]+',args.username):parser.error('Invalid GitHub username')
    events=get_json(f'users/{args.username}/events/public?per_page=100')
    records=records_from(events,args.username)
    args.output.mkdir(parents=True,exist_ok=True)
    updated=datetime.now(ZONE)
    (args.output/'activity.json').write_text(json.dumps({'username':args.username,'source':'GitHub public events','updated_at':updated.isoformat(),'records':records},ensure_ascii=False,indent=2)+'\n')
    for dark in [False,True]:
        for mobile in [False,True]:
            name=f'engineering-log-{"mobile-" if mobile else ""}{"dark" if dark else "light"}.svg'
            (args.output/name).write_text(render(records,args.username,updated,dark,mobile))
    print(f'Rendered {len(records)} real public activity records.')
    for record in records:print(record['type'],record['repository'],record['reference'],record['title'])
