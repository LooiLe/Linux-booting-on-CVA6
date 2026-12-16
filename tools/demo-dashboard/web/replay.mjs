// Playback uses a display clock. Original records and timestamps are never rewritten.
export const stages = ["Platform", "IPC", "Workers"];
const rates = [.25, .5, .75, 1];

function stageCuts(rows) {
  const first = predicate => rows.findIndex(row => row.event && predicate(row.event));
  const marker = n => first(e => e.type === "stage" && e.stage === n);
  const cuts = [0, marker(1), marker(2), rows.length];
  for (let i = cuts.length - 2; i > 0; --i)
    if (cuts[i] < 0 || cuts[i] > cuts[i+1]) cuts[i] = cuts[i+1];
  return cuts;
}

export class Replay {
  constructor(rows, speed = .5) {
    this.rows = rows;
    this.cuts = stageCuts(rows);
    this.speed = rates.includes(speed) ? speed : .5;
    this.autoPause = true;
    this.seek(0);
  }
  seek(stage, start = false) {
    this.stage = Math.max(0, Math.min(stages.length - 1, stage));
    this.index = this.cuts[this.stage+(start ? 0 : 1)];
    this.time = this.rows[this.index-1]?.at ?? 0;
    this.playing = false;
    return this.rows.slice(0,this.index);
  }
  walkthrough(stage=this.stage) {
    const first=this.cuts[stage], last=this.cuts[stage+1];
    const matches=(from,to,types)=>this.rows.slice(from,to)
      .flatMap((row,i)=>types.includes(row.event?.type)?[from+i+1]:[]);
    if(stage===0) return matches(first,last,["identity","platform","policy"]);
    if(stage!==2) return [];
    const pairs=[];
    const seen=new Set();
    for(let i=first;i<last;i++) {
      const event=this.rows[i].event;
      if(event?.type!=="worker") continue;
      seen.add(event.tid);
      if(seen.size===2) { pairs.push(i+1); seen.clear(); }
    }
    const samples=pairs.length>5 ? [0,.25,.5,.75,1].map(f=>pairs[Math.round((pairs.length-1)*f)]) : pairs;
    return [...new Set([...samples,...matches(first,last,["switches"]).slice(-1),
      ...matches(first,last,["checks","reaped","exit"]).slice(-1)])].sort((a,b)=>a-b);
  }
  reveal(index) {
    this.index=index;
    this.time=this.rows[index-1]?.at ?? 0;
    this.playing=false;
    return this.rows.slice(0,index);
  }
  ipcStep(direction) {
    const start=this.cuts[1], end=this.cuts[2];
    const indices=[];
    for(let i=start;i<end;i++)
      if (["request","response"].includes(this.rows[i].event?.type)) indices.push(i+1);
    const next=direction>0 ? indices.find(i=>i>this.index) :
      indices.findLast(i=>i<this.index) ?? (this.index>start ? start : undefined);
    if(next===undefined) return null;
    this.index=next;
    this.time=this.rows[next-1]?.at ?? 0;
    this.playing=false;
    return this.rows.slice(0,next);
  }
  play(now) {
    if (this.index >= this.rows.length) return;
    this.playing = true;
    this.clock = now;
    // Present the next view when resuming from a stage-end hold.
    while (this.stage < stages.length - 1 && this.index === this.cuts[this.stage+1])
      this.stage++;
  }
  tick(now) {
    if (!this.playing) return [];
    const available = this.time + (now-this.clock)*this.speed;
    this.clock = now;
    const emitted = [];
    while (this.index < this.rows.length && this.rows[this.index].at <= available) {
      const row = this.rows[this.index++];
      emitted.push(row);
      if (this.index >= this.cuts[this.stage+1]) {
        if (this.autoPause) {
          this.playing = false;
          this.time = row.at;
          return emitted;
        }
        while (this.stage < stages.length - 1 && this.index >= this.cuts[this.stage+1]) this.stage++;
      }
    }
    this.time = available;
    if (this.index >= this.rows.length) this.playing = false;
    return emitted;
  }
  pause(now) {
    const rows = this.tick(now);
    this.playing = false;
    return rows;
  }
  setSpeed(value, now) {
    if (!rates.includes(value)) return [];
    const rows = this.tick(now);
    this.speed = value;
    return rows;
  }
}
