import assert from "node:assert/strict";
import {Replay} from "./web/replay.mjs";

const row = (id,at,event) => ({id,at,event});
const rows=[
  row(1,0,{type:"identity"}),
  row(2,10,{type:"stage",stage:1}),
  row(3,20,{type:"request"}),
  row(4,220,{type:"response"}),
  row(5,240,{type:"stage",stage:2}),
  row(6,520,{type:"worker",elapsed:20182,batches:438}),
  row(7,550,{type:"stage",stage:3}),
  row(8,570,{type:"poll",elapsed:14445}),
  row(9,700,{type:"stage",stage:4}),
  row(10,800,{type:"exit",code:0})
];
const original=JSON.stringify(rows);
const r=new Replay(rows);
assert.equal(r.speed,.5);
assert.equal(r.index,1);
assert.equal(r.playing,false);
r.play(100);
assert.deepEqual(r.tick(150).map(x=>x.id),[2,3]);
assert.deepEqual(r.pause(250),[]);
assert.equal(r.time,75);
assert.deepEqual(r.tick(1800),[]);
r.play(2000);
assert.deepEqual(r.setSpeed(.25,2010),[]);
assert.equal(r.time,80);
assert.deepEqual(r.tick(2570).map(x=>x.id),[4]);
assert.equal(r.playing,false);
assert.equal(r.stage,1);
r.play(2600);
assert.deepEqual(r.tick(4000).map(x=>x.id),[5,6,7,8]);
assert.equal(r.stage,2);
assert.deepEqual(r.seek(2).map(x=>x.id),rows.map(x=>x.id));
assert.deepEqual(r.walkthrough(2),[10]);
assert.deepEqual(r.seek(0).map(x=>x.id),[1]);
r.autoPause=false;
r.setSpeed(1,5000);
r.play(5000);
assert.deepEqual(r.tick(6500).map(x=>x.id),[2,3,4,5,6,7,8,9,10]);
assert.equal(r.stage,2);
assert.equal(r.playing,false);
assert.equal(JSON.stringify(rows),original);
const sparse=new Replay([row(1,0,{type:"identity"}),row(2,50,{type:"exit",code:1})]);
assert.equal(sparse.seek(2).at(-1).event.code,1);
const steps=new Replay(rows);
steps.seek(1,true);
assert.equal(steps.ipcStep(1).at(-1).event.type,"request");
assert.equal(steps.ipcStep(1).at(-1).event.type,"response");
assert.equal(steps.ipcStep(1),null);
assert.equal(steps.ipcStep(-1).at(-1).event.type,"request");
assert.equal(steps.ipcStep(-1).at(-1).event.type,"identity");
assert.equal(steps.ipcStep(-1),null);
assert.equal(steps.playing,false);
console.log("Replay speed, pause, automatic advance, seek, restart and exact event order PASS");
