"""Who could use the heat near the eight farms? Nearest places and distilleries in OpenStreetMap, straight-line km. OSM data (c) OpenStreetMap contributors, ODbL."""
import sys,json,math,urllib.request,urllib.parse

R={int(r['Ref ID']):r for r in json.load(open('repd_wind.json'))}
def ll(E,N): # OSGB36 national grid to WGS84, good to about 5 m with a Helmert shift
    a,b=6377563.396,6356256.909;F0=.9996012717;p0,l0=math.radians(49),math.radians(-2);e2=1-b*b/a/a;n=(a-b)/(a+b);p=p0;M=0
    while abs(N+100000-M)>1e-5:
        p=(N+100000-M)/(a*F0)+p;d,s=p-p0,p+p0
        M=b*F0*((1+n+1.25*n**2+1.25*n**3)*d-(3*n+3*n**2+21/8*n**3)*math.sin(d)*math.cos(s)+(15/8*n**2+15/8*n**3)*math.sin(2*d)*math.cos(2*s)-35/24*n**3*math.sin(3*d)*math.cos(3*s))
    v=a*F0/math.sqrt(1-e2*math.sin(p)**2);r=v*(1-e2)/(1-e2*math.sin(p)**2);h=v/r-1;t=math.tan(p);x=E-400000;c=math.cos(p)
    P=p-t/(2*r*v)*x**2+t/(24*r*v**3)*(5+3*t*t+h-9*t*t*h)*x**4;L=l0+x/(c*v)-x**3/(6*c*v**3)*(v/r+2*t*t)
    v=a/math.sqrt(1-e2*math.sin(P)**2);X,Y,Z=v*math.cos(P)*math.cos(L),v*math.cos(P)*math.sin(L),v*(1-e2)*math.sin(P)
    s=1-20.4894e-6;rx,ry,rz=[math.radians(q/3600) for q in(.1502,.2470,.8421)];X,Y,Z=446.448+X*s-rz*Y+ry*Z,-125.157+rz*X+s*Y-rx*Z,542.06-ry*X+rx*Y+s*Z
    a,b=6378137,6356752.3142;e2=1-b*b/a/a;q=math.hypot(X,Y);P=math.atan2(Z,q*(1-e2))
    for _ in range(6): v=a/math.sqrt(1-e2*math.sin(P)**2);P=math.atan2(Z+e2*v*math.sin(P),q)
    return math.degrees(P),math.degrees(math.atan2(Y,X))
F={'Viking':6828,'Gordonbush Extension':3435,'Dorenell':4244,'Beinn an Tuirc 3':3292,'Benbrack':3503,'Cumberhead':5455,'Hagshaw Hill':7456,'North Kyle':4586} # Beinn an Tuirc 3: phase 1's position; North Kyle: South Kyle next door
km=lambda a,b:6371*2*math.asin(math.sqrt(math.sin(math.radians(a[0]-b[0])/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(math.radians(a[1]-b[1])/2)**2))
P={n:ll(float(R[i]['X-coordinate']),float(R[i]['Y-coordinate'])) for n,i in F.items()};print({k:tuple(round(x,3) for x in v) for k,v in P.items()})
q='[out:json][timeout:50];('+''.join(f'nwr(around:25000,{a:.5f},{b:.5f})["craft"="distillery"];nwr(around:25000,{a:.5f},{b:.5f})["industrial"="distillery"];nwr(around:25000,{a:.5f},{b:.5f})["man_made"="works"]["name"];node(around:25000,{a:.5f},{b:.5f})["place"~"^(town|village|city)$"];' for a,b in P.values())+');out center tags;'
d=json.load(urllib.request.urlopen(urllib.request.Request('https://overpass-api.de/api/interpreter',data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'research-script/1.0'}),timeout=70))['elements'];print(len(d))
for n,c in P.items():
    S=[]
    for e in d:
        t=e['tags'];z=(e.get('lat') or e['center']['lat'],e.get('lon') or e['center']['lon']);k=km(c,z)
        if k<=25 and t.get('name'): S.append((round(k,1),t.get('place') or 'distillery' if t.get('place') or 'distillery' in(t.get('craft'),t.get('industrial')) else 'works',t['name'],t.get('population','')))
    S=sorted(set(S));print('\n'+n);[print('  ',kind,[x for x in S if x[1]==kind][:5]) for kind in('city','town','village','distillery','works')]
