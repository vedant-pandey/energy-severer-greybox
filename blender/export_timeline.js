// Export reproducible film samples; Blender frames are 1-indexed.
const S=require('../scene');
const stride=Number(process.argv[2]||6);
if(!Number.isInteger(stride)||stride<1||stride>24)throw Error('stride must be 1–24');
const frames=[];
for(let i=0;i<S.TOTAL;i+=stride)frames.push(S.sample(i));
if(frames.at(-1).f!==7199)frames.push(S.sample(7199));
console.log(JSON.stringify({fps:S.FPS,total:S.TOTAL,shots:S.shots,frames}));
