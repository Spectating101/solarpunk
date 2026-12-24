import json,fetch as F
from concurrent.futures import ThreadPoolExecutor as T
U=sorted([x for x in json.load(open(F.H+'/units.json')) if x['elexonBmUnit'] and float(x['generationCapacity'] or 0)>=50],key=lambda x:float(x['generationCapacity']))
with T(5) as p: list(p.map(F.one,U))
print('back done',len(U))
