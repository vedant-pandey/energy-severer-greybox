const assert=require('node:assert/strict'), S=require('./scene.js');
assert.equal(S.TOTAL,S.END*S.FPS);assert.equal(S.shots.length,4);
let counts=[0,0,0,0],last=null,min=Infinity,maxJump=0;
for(let f=0;f<S.TOTAL;f++){let s=S.sample(f);counts[s.shot]++;assert.equal(s.f,f);assert(s.camera.every(Number.isFinite));assert(s.camera[1]>.5);assert(s.lens>=23.8&&s.lens<=35.2);for(let p of [s.hero,s.rival]){let dist=Math.hypot(s.camera[0]-p[0],s.camera[2]-p[2]);min=Math.min(min,dist);assert(dist>1.1,'camera clearance at '+f)}if(last){let jump=S.len(S.sub(s.camera,last.camera));maxJump=Math.max(maxJump,jump);assert(jump<.3,'camera jump at '+f)}last=s}
assert.deepEqual(counts,[1440,2016,2016,1728]);assert.equal(S.sample(-3).f,0);assert.equal(S.sample(7200).f,7199);assert.deepEqual(S.sample(2678),S.sample(2678));console.log({counts,minCameraClearance:min,maxFrameDisplacement:maxJump});
