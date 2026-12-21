import assert from "node:assert/strict";
import {TraceReplay, speeds} from "./web/trace-replay.mjs";

const switches = [
  {us: 1010, next:{kind:"worker-a"}},
  {us: 1010, next:{kind:"other"}},
  {us: 1020, next:{kind:"idle"}},
  {us: 1060, next:{kind:"worker-b"}},
  {us: 1080, next:{kind:"idle"}},
];
const trace = {markers:[1000,1100], switches};
const original = JSON.stringify(trace);
const replay = new TraceReplay(trace);
assert.equal(replay.speed, .5);
assert.equal(replay.playing, false);
assert.equal(replay.index, -1);
replay.step(1);
assert.equal(replay.index, 0);
replay.step(1);
assert.equal(replay.index, 1);
assert.equal(replay.position, 10);
replay.step(-1);
assert.equal(replay.index, 0);
replay.seek(10);
assert.equal(replay.index, 1);
replay.jumpToWorker("worker-b");
assert.equal(replay.index, 3);
replay.jumpToWorker("worker-a");
assert.equal(replay.index, 0);
replay.setZoom(4);
assert.equal(replay.width, 25);
replay.pan(999);
assert.equal(replay.left, 75);
assert.equal(replay.position, 10);
assert.equal(replay.index, 0);
replay.focus();
assert.equal(replay.left, 0);
for (const speed of speeds) {
  replay.restart();
  replay.setSpeed(speed, 0);
  replay.play(0);
  replay.tick(.011 / speed);
  assert.equal(replay.index, 1);
  replay.pause(.021 / speed);
  assert.equal(replay.index, 2);
  replay.tick(900);
  assert.equal(replay.index, 2);
  replay.play(1000);
  replay.tick(1000 + .09 / speed);
  assert.equal(replay.index, 4);
  assert.equal(replay.position, 100);
  assert.equal(replay.playing, false);
}
replay.restart();
replay.setSpeed(.5, 0);
replay.play(0);
replay.setSpeed(1,.02);
assert.equal(replay.position,10);
replay.tick(.04);
assert.equal(replay.position,30);
assert.equal(replay.index,2);
assert.equal(JSON.stringify(trace), original);
console.log("Scheduler replay controls and fixed event ordering PASS");
