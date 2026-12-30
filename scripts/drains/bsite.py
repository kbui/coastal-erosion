import re
s=open('/tmp/d/build.py').read().split('# overview')[0]
s=re.sub(r"(?m)^S=\[\('north'.*$","S=[('ravine','Westline ravine',26,58,1,-45,300)]",s)
exec(s)
near=[(g.distance(shapely.Point(3012,425)),w) for g,w in rd];print('road dist from rim',sorted(near)[:4])
for q in json.load(open('segment.json')):
    if q['g']['type']=='LineString':
        g=stf(lambda a,c,*_:(np.asarray(inv(a,c)[0])-541800,4168800-np.asarray(inv(a,c)[1])),shapely.force_2d(shape(q['g'])))
        dd=g.distance(shapely.Point(3012,425))
        if dd<110:print(round(dd),q.get('class'),q.get('subtype'),q.get('name') or q.get('names'))
