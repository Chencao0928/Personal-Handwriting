// Convert one clean, generated ink plate into absolute cubic paths in source pixels.
const fs = require('node:fs');
const sharp = require('sharp');
const {Potrace} = require('potrace');

async function trace() {
  const [input, output, level='82'] = process.argv.slice(2);
  const threshold = Number(level);
  if (!input || !output || !Number.isInteger(threshold) || threshold<1 || threshold>254)
    throw Error('Usage: node trace.cjs ink.png contours.json [threshold 1..254]');
  const img = sharp(input);
  const {width, height} = await img.metadata();
  if (width*height > 12000000) throw Error('Use a smaller ink plate (up to 12 MP).');
  const buf = await img.flatten({background:'#fff'}).resize(width*2,height*2,{kernel:'cubic'}).png().toBuffer();
  const tracer = new Potrace({threshold,turdSize:3,alphaMax:1.13,optTolerance:0.28});
  await new Promise((resolve,reject)=>tracer.loadImage(buf,e=>e?reject(e):resolve()));
  const path = tracer.getPathTag().match(/\bd="([^"]+)"/)?.[1] || '';
  if (/[a-zA-Z]/.test(path.replace(/[MLCZ]/g,''))) throw Error('Unexpected path command');
  const contours = [];
  for (const [,cmd,values] of path.matchAll(/([MLC])([^MLCZ]+)/g)) {
    const nums = values.trim().split(/[\s,]+/).map(n=>Number(n)/2);
    const stride = cmd==='C'?6:2;
    if (nums.length%stride || nums.some(v=>!Number.isFinite(v))) throw Error('Bad path');
    if (cmd==='M') contours.push([]);
    for (let k=0;k<nums.length;k+=stride)
      contours.at(-1).push([cmd==='M' && k?'L':cmd,...nums.slice(k,k+stride)]);
  }
  if (!contours.length) throw Error('No ink found. Check the plate and threshold.');
  fs.writeFileSync(output,JSON.stringify({width,height,threshold,contours}),{flag:'wx'});
  console.log({width,height,threshold,contours:contours.length});
}
trace().catch(e=>{console.error(e.message);process.exitCode=1});
