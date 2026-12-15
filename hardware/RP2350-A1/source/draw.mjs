import {mesh,base,lid,board,A,C,box,cyl} from './case.mjs'
import {PNG} from 'pngjs'
import {Resvg} from '@resvg/resvg-js'
import fs from 'node:fs'
const width=1680,height=1020,canvas=new PNG({width,height}),depth=new Float32Array(width*height).fill(-1e5)
const draw=(m,col,X,Y,s)=>{
 const {v,t}=mesh(m)
 const P=[]
 for(let i=0;i<v.length;i+=3){
 const [x,y,z]=v.slice(i,i+3),u=.84*x+.543*y,w=.543*x-.84*y
 P.push([X+s*u,Y+s*(.65*w-.76*z),.76*w+.65*z])
 }
 for(let i=0;i<t.length;i+=3){
 const [a,b,c]=t.slice(i,i+3).map(j=>P[j]), u=b.map((x,j)=>x-a[j]),w=c.map((x,j)=>x-a[j])
 const [nx,ny,nz]=[0,1,2].map((_,j)=>u[(j+1)%3]*w[(j+2)%3]-u[(j+2)%3]*w[(j+1)%3])
 if(nz>=0)continue
 const k=.59+.56*(.45*nx+.18*ny-.87*nz)/Math.hypot(nx,ny,nz)
 for(let y=Math.floor(Math.min(a[1],b[1],c[1]));y<=Math.max(a[1],b[1],c[1]);y++)
 for(let x=Math.floor(Math.min(a[0],b[0],c[0]));x<=Math.max(a[0],b[0],c[0]);x++){
 const f=((x-a[0])*w[1]-(y-a[1])*w[0])/nz,g=((y-a[1])*u[0]-(x-a[0])*u[1])/nz
 if(f<0||g<0||f+g>1)continue
 const d=a[2]+f*u[2]+g*w[2],p=x+y*width
 if(depth[p]>=d)continue
 depth[p]=d
 canvas.data.set([...col.map(q=>Math.min(255,k*q)),255],p*4)
 }
 }
}
const blue=[41,65,84],ice=[171,211,212],metal=[177,182,185],gold=[251,152,45]
for(const [X,Y,s,gap] of [[415,646,11,0],[1235,833,9.5,47]]){
 const paint=(m,col,h=0)=>draw(m.translate([0,0,h]),col,X,Y,s)
 paint(base,blue);paint(lid,ice,gap)
 const b=(m,col)=>paint(m,col,gap*.46)
 b(board,[34,123,93]);b(A,metal);b(C,metal);b(box(26.42,0,5,0.1,13,10.4),[26,33,39]);b(box(26.51,0,8,0.1,11,9.7),metal)
 b(box(0,0,4.4,7,7,5.5),blue)
 for(const [x,y] of [[-14.8,-4.5],[-14.8,4.5],[10.7,3.8]]){b(box(x,y,4.4,4.5,3.4,6),metal);b(cyl(x,y,6,1.5,7),gold)}
 for(let j=0;j<20;j++)for(let y of [-8.9,8.9])b(cyl(-24.13+j*2.54,y,4.4,.72,4.5),gold)
}
const img=PNG.sync.write(canvas).toString('base64')
const svg=`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1680" height="1020"><rect width="100%" height="100%" fill="#f2f5f6"/><g font-family="Arial" fill="#203748"><text x="65" y="90" font-weight="bold" font-size="51">RP2350A    /    DUAL USB</text><text x="65" y="143" font-size="27">54.4 × 27.5 × 13.4 mm     •     SNAP FIT     /     2 PARTS</text><path d="M65 180H1615 M812 210V950" stroke="#bbcccf" stroke-width="2"/><text x="65" y="250" font-size="27">01    ASSEMBLED</text><text x="855" y="250" font-size="27">02    EXPLODED</text><image width="1680" height="1020" xlink:href="data:image/png;base64,${img}"/><text x="65" y="932" font-size="24">USB-C     /     BOOT + P23                 RUN     /     USB-A</text></g></svg>`
fs.writeFileSync('Preview.png',new Resvg(svg).render().asPng())
