// Encode the virtual display's XWD capture as PNG. No cropping or overlays.
import {readFileSync,writeFileSync} from 'node:fs'
import {deflateSync} from 'node:zlib'
import assert from 'node:assert/strict'
const src=readFileSync(process.argv[2]), field=i=>src.readUInt32BE(i*4)
const w=field(4), h=field(5), stride=field(12), start=field(0)+12*field(19)
assert(["1280x800","1536x2048","1920x1080"].includes(w+"x"+h))
assert.deepEqual([field(1),field(2),field(3),w,h,field(7),stride,field(14),field(15),field(16)],
                 [7,2,24,w,h,0,w*4,0xff0000,0xff00,255])
assert.equal(src.length,start+h*stride)
const pixels=Buffer.alloc((3*w+1)*h)
for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const s=start+y*stride+field(11)/8*x, d=y*(3*w+1)+1+x*3
  pixels[d]=src[s+2]; pixels[d+1]=src[s+1]; pixels[d+2]=src[s]
}
function word(n){const b=Buffer.alloc(4); b.writeUInt32BE(n>>>0); return b}
function chunk(name,data){
  const b=Buffer.concat([Buffer.from(name),data])
  let crc=-1
  for (const byte of b){
    crc^=byte
    for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)
  }
  return Buffer.concat([word(data.length),b,word(~crc)])
}
writeFileSync(process.argv[3],Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
  chunk('IHDR',Buffer.concat([word(w),word(h),Buffer.from([8,2,0,0,0])])),
  chunk('IDAT',deflateSync(pixels)),chunk('IEND',Buffer.alloc(0))]))
