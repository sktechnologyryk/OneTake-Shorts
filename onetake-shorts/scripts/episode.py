"""Reserve a distinct episode in a shared series workspace. No network or generation."""
import argparse,json,re,unicodedata
from pathlib import Path

def slug(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    out=re.sub('[^a-z0-9]+','-',s).strip('-')[:72]
    if not out:raise SystemExit("Please add a searchable English short name")
    return out

def reserve(topic,mechanism,root):
    key=slug(mechanism)
    name=slug(topic)
    if key in {'mail-crane','mail-on-the-fly','moving-train-mail'}:
        raise SystemExit('The mail pickup was used in the pilot. Choose a different mechanism.')
    for path in root.glob("*/brief.json"):
        old=json.loads(path.read_text(encoding='utf-8-sig'))
        if slug(old['mechanism'])==key or slug(old['topic'])==name:
            raise SystemExit("Already planned. Resume "+str(path)+" or pick a fresh mechanism.")
    p=root/name
    if p.exists():raise SystemExit("Existing folder, no files changed")
    p.mkdir(parents=True,exist_ok=False)
    data=dict(topic=topic,mechanism=key,status='research',size=[1440,2560],fps=60,camera_count=1,sources=[],beats=[])
    (p/'brief.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    for folder in ('boards','art','scene','sound','delivery'): (p/folder).mkdir()
    print(p.resolve())

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('topic')
    a.add_argument('--mechanism',required=True)
    a.add_argument('--root',type=Path,default=Path('episodes'))
    x=a.parse_args()
    reserve(x.topic,x.mechanism,x.root)
