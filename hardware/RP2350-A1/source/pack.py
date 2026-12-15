import json,zipfile,struct,collections,xml.etree.ElementTree as ET
obj=items=''
for i,(part,name) in enumerate(zip(json.load(open('print.json')),['01-Tray','02-Cover']),1):
 v,t=part['v'],part['t']
 xyz=''.join('<vertex x="%.7f" y="%.7f" z="%.7f"/>'%tuple(v[k:k+3]) for k in range(0,len(v),3))
 tr=''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t[k:k+3]) for k in range(0,len(t),3))
 obj+=f'<object id="{i}" type="model" name="{name}"><mesh><vertices>{xyz}</vertices><triangles>{tr}</triangles></mesh></object>'
 items+=f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 128 {110 if i==1 else 146} 0"/>'
for name in ('01-Tray','02-Cover','Test-Width'):
 data=open(name+'.stl','rb').read(); edges=collections.Counter()
 for a in struct.iter_unpack('<12x9f2x',data[84:]):
  p=[a[:3],a[3:6],a[6:9]]
  edges.update(zip(p,p[1:]+p[:1]))
 assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
 print(name,len(edges)//3,'closed')
with zipfile.ZipFile('RP2350-A1.3mf','w',8) as f:
 f.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
 f.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
 f.writestr('3D/3dmodel.model',f'<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>{obj}</resources><build>{items}</build></model>')
with zipfile.ZipFile('RP2350-A1.3mf') as f:
 assert not f.testzip()
 for path in f.namelist():ET.fromstring(f.read(path))
