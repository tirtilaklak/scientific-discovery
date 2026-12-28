"""Require exact manifest coverage of the Git index and unaltered bytes."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[1]

def validate(raw,names):
    entries={}
    for line in raw.splitlines():
        match=re.fullmatch(r'([0-9a-f]{64})  (.+)',line)
        if not match or match[2] in entries:
            raise ValueError('Invalid or repeated manifest line')
        entries[match[2]]=match[1]
    if not entries or set(entries)!=names-{'SHA256SUMS'}:
        raise ValueError('Missing or unexpected manifest entries')
    for name,digest in entries.items():
        file=ROOT/name
        if file.is_symlink() or not file.is_file() or sha256(file.read_bytes()).hexdigest()!=digest:
            raise ValueError('Invalid file '+name)
    return len(entries)

if __name__=='__main__':
    names=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().rstrip('\0').split('\0'))
    raw=(ROOT/'SHA256SUMS').read_text()
    count=validate(raw,names)
    for bad in ('', raw.split('\n',1)[1], raw+raw.split('\n')[0]+'\n'):
        try:
            validate(bad,names)
        except ValueError:
            continue
        raise RuntimeError('Rejected manifest control was accepted')
    print('Matched all',count,'manifest entries. Rejected empty, truncated and duplicate manifests.')
