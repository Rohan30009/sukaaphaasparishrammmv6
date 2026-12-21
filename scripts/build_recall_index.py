#!/usr/bin/env python3
"""Regenerate small catalogue after any approved recall edit."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'data'/'recall'
index={}
for subject in ['polity','economy','geography','environment','science','history']:
    d=json.loads((root/f'{subject}.json').read_text())
    for m in d['modules'].values():
        m['reading_levels']={'quick_recall':m.get('reading_levels',{}).get('quick_recall','')}
    index[subject]=d
(root/'index.json').write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')))
