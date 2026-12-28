"""Exercise packet fidelity under normal and optimized Python. Supply a checked source cache."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from packet import check, digest, packet, verify_packet

def run(cache):
    with TemporaryDirectory() as tmp:
        base=Path(tmp)/'private'
        check(packet(cache,base)==26,'blank packet')
        key=base/'key.json'
        orig=key.read_bytes()
        index=json.loads(orig)
        def reject(path,replacement):
            saved=path.read_bytes() if path.exists() else None
            try:
                if replacement is None:
                    path.unlink()
                else:
                    path.write_bytes(replacement)
                try:
                    verify_packet(cache,base)
                except (ValueError,FileNotFoundError):
                    return
                raise RuntimeError('accepted altered '+path.name)
            finally:
                if saved is None:
                    path.unlink()
                else:
                    path.write_bytes(saved)
        bad=dict(index)
        bad['R01']=index['R02']
        reject(key,json.dumps(bad).encode())
        bad['R01']=dict(index['R01'],id='case9999')
        reject(key,json.dumps(bad).encode())
        reader=base/'reader'
        reject(reader/'key.json',orig)
        reject(reader/'scores.csv',b'')
        reject(reader/'rubric.txt',b'')
        reject(base/'original/R01.json',b'{}')
        reject(base/'after-grading/guesses.csv',None)
        file=reader/'R01.txt'
        reject(file,None)
        reject(file,file.read_bytes()[:70])
        for b in [file.read_bytes().replace(b'Response\n',b'Response\n0.034 ',1),
                  file.read_bytes().replace(b'Response\n',b'Response\n\n',1)]:
            modified=dict(index)
            modified['R01']=dict(index['R01'],digest=digest(b))
            key.write_text(json.dumps(modified))
            reject(file,b)
            key.write_bytes(orig)
        check(verify_packet(cache,base)==26,'restored blank packet')
        print('26 original matches, 11 altered packets rejected')

if __name__=='__main__':
    run(Path(sys.argv[1]))
