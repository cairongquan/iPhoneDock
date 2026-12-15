// mm. Run with Node 20 after npm install manifold-3d@4.0.0
import Module from 'manifold-3d'
import fs from 'node:fs'
const lib=await Module(); lib.setup()
const {Manifold:M}=lib
const pcbWidth=20.32, clearance=.39, side=pcbWidth/2+clearance, wall=side+1.6, skirt=wall+.30, edge=skirt+1.30
const box=(x,y,a,l,w,b)=>M.cube([l,w,b-a]).translate([x-l/2,y-w/2,a])
const cyl=(x,y,a,r,b)=>M.cylinder(b-a,r,r,48).translate([x,y,a])
const signs=[-1,1]
const round=(l,w,a,b,r,x=0,y=0)=>M.hull(signs.flatMap(i=>signs.map(j=>cyl(x+i*(l/2-r),y+j*(w/2-r),a,r,b))))
const H=13.4
let base=round(54.4,wall*2,0,6.8,2.3).subtract(round(51.6,side*2,1.6,8,.7))
let lid=round(54.4,edge*2,1.8,H,2.65).subtract(round(51.6,skirt*2,7.1,11.8,1.2)).subtract(box(0,0,0,60,skirt*2,7.1))
// End relief for both connector bodies and cable boots.
for(const s of signs){
 const cut=box(s*27,0,1.6,5,s<0?15.6:16.8,s<0?9.6:12)
 base=base.subtract(cut); lid=lid.subtract(cut)
 // Edge rails clear the underside solder joints. Top fingers hold the PCB.
 base=base.add(box(0,s*(side-.92),1.55,49,1.9,3.4))
 for(const x of [-21,0,20]){
 lid=lid.add(box(x,s*(side-.84),4.8,4,1.6,11.95))
 lid=lid.add(box(x,s*(side+.5),7.05,4,1.55,11.95))
 }
 // Two compliant skirt tabs with radiused slit ends and cammed catches
 for(const x of [-5.7,5.7]){
 lid=lid.subtract(box(x,s*skirt,0,1.05,4,10.2)).subtract(M.cylinder(4,.72,.72,32).rotate([90,0,0]).translate([x,s*skirt+2,10.2]))
 }
 lid=lid.subtract(box(0,s*skirt,3.4,6.6,4,5.7))
 const ramp=M.hull([box(0,s*(wall-.1),3.65,5.8,.2,5.45),box(0,s*(wall+.61),4.35,5.8,.14,4.7)])
 base=base.add(ramp)
}
// Recessed push button access, and five diagonal cooling slots
for(const [x,y] of [[-14.8,-4.5],[-14.8,4.5],[10.7,3.8]]){
 lid=lid.subtract(cyl(x,y,11,3.25,15)).subtract(M.cylinder(.85,3.25,4.1,48).translate([x,y,12.65]))
}
for(let i=-2;i<=2;i++)lid=lid.subtract(round(1.65,10.2,11,15,.82).rotate([0,0,-23]).translate([-2.1+3.35*i,0,0]))
const gauge=base.intersect(box(-10,0,-1,7,30,8)).translate([10,0,0])
const cap=lid.rotate([180,0,0]).translate([0,0,H])
const mesh=m=>{const {vertProperties:v,triVerts:t}=m.getMesh();return {v:Array.from(v),t:Array.from(t)}}
const save=(name,m)=>{
 const {v,t}=mesh(m),b=Buffer.alloc(84+50*t.length/3)
 b.writeUInt32LE(t.length/3,80)
 for(let i=0;i<t.length;i+=3){
 const [a,c,d]=t.slice(i,i+3).map(k=>v.slice(k*3,k*3+3))
 const u=c.map((x,j)=>x-a[j]),w=d.map((x,j)=>x-a[j])
 const n=[0,1,2].map((_,j)=>u[(j+1)%3]*w[(j+2)%3]-u[(j+2)%3]*w[(j+1)%3])
 const l=Math.hypot(...n)
 if(!l)throw Error('zero area')
 ;[...n.map(x=>x/l),...a,...c,...d].forEach((x,j)=>b.writeFloatLE(x,84+50*i/3+4*j))
 }
 console.log(name,m.status(),m.decompose().length,m.volume(),m.boundingBox())
 fs.writeFileSync(name+'.stl',b)
}
const board=round(50.8,pcbWidth,3.4,4.4,1)
const A=box(21.4,0,4.4,10,14.7,11)
const C=box(-22.9,0,4.4,7.4,9.5,7.8)
for(const [a,b] of [[base,lid],...[board,A,C].flatMap(p=>[[p,base],[p,lid]])])if(a.intersect(b).volume()>1e-4)throw Error('collision')
save('01-Tray',base);save('02-Cover',cap);save('Test-Width',gauge)
fs.writeFileSync('print.json',JSON.stringify([mesh(base),mesh(cap)]))
export {mesh,base,lid,board,A,C,box,cyl}
