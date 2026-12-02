from pathlib import Path
import hashlib,json,zipfile
P=Path(__file__).resolve().parents[1]
files={str(f.relative_to(P)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(P.rglob('*')) if f.is_file() and f.suffix not in ['.FCBak','.pyc'] and f.name not in ['manifest.json','checksums.sha256'] and '.FCBak' not in f.name}
(P/'manifest.json').write_text(json.dumps({'status':'computationally validated enclosure meshes; physical/functional acceptance open','seed':20261110,'historical_cells':55,'historical_relief_mm':1.8,'exact_V23_seed_reconstruction':False,'mating_allowance_mm':.2,'files':files},indent=2))
(P/'checksums.sha256').write_text(''.join(v+'  '+k+'\n' for k,v in files.items()))
z=P.parent/(P.name+'.zip')
with zipfile.ZipFile(z,'w',zipfile.ZIP_STORED) as q:
 for n in list(files)+['manifest.json','checksums.sha256']:q.write(P/n,P.name+'/'+n)
with zipfile.ZipFile(z) as q:assert q.testzip() is None
print(z,z.stat().st_size)
