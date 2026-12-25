"""contracts.json: each farm's official price contract, in 2026 pounds per MWh, from the files lccc/get.py and lccc/strike.py save.
Contracts that have not started: the 2012 auction price raised by the factor seen at Benbrack (77.73 / 52.29), which also gives the published AR6 price."""
import json,glob
C={r['CFD_ID']:r for r in json.load(open(glob.glob('lccc/cfd-contract*')[0]))};F=77.73/52.29;S=json.load(open('lccc/strike.json'))
last=lambda c:float(max(S[c],key=lambda r:r['Settlement_Date'])['Strike_Price_GBP_Per_MWh'])
K={'Dorenell':(['AAA-DOR-182'],last('AAA-DOR-182'),None),'Kype Muir':(['AAA-BAN-189'],last('AAA-BAN-189'),None),'Middle Muir':(['AAA-BAN-192'],last('AAA-BAN-192'),None),
'Benbrack':(['AR5-BWI-610','AR6-BEN-610','AR6-BWA-610'],(31.1*last('AR5-BWI-610')+36*last('AR6-BEN-610'))/67.1,None),
'Viking':(['AR4-VWF-910','AR5-VWA-910'],(220*46.39+223.6*52.29)/443.6*F,'2027'),'North Kyle':(['AR4-NKE-610'],42.47*F,'2027'),'Hagshaw Hill':(['AR4-HHR-610'],42.47*F,'2027'),'Limekiln':(['AR5-LIW-610'],52.29*F,'2028')}
o={}
for n,(ids,k,starts) in K.items():
    assert all(i in C for i in ids)
    if starts: assert min(C[i]['Expected_Start_Date'][:4] for i in ids)==starts and not any(S.get(i) for i in ids)
    o[n]=dict(ids=ids,strike=round(k,1),starts=starts)
json.dump(o,open('contracts.json','w'),indent=1);print(o)
