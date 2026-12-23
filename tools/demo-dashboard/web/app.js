import {Replay, stages} from "./replay.mjs";
const $ = id => document.getElementById(id);
const set = (id, value) => { $(id).textContent = value; };
const num = value => value == null ? "—" : new Intl.NumberFormat("en-US").format(value);
const stateColors = {done:"success", cancelled:"warning", expired:"warning"};
let epoch = -1, cursor = 0, model, status, notice = "", replay = null, source = null;
let held = null, buffered = 0, shownStage = 0, loading = false, replayRequest = 0, initialized = false;
let guided = false;
let selectedIPC = null, renderedHistory = null;
const empty = () => ({platform:{}, ids:{tids:[]}, byTid:new Map(), samples:new Map(),
  polls:new Map(), jobs:new Map(), raw:[], checks:null, reaped:null, exit:null,
  events:0, unknown:0, submitted:0, running:null, retained:null, stage:null, errors:0, history:[]});
model = empty();

function note(message) {
  notice = message;
  $("notice").hidden = !notice;
  set("notice", notice);
}

function drawIPC(history, position) {
  const d3=globalThis.d3;
  if (!d3) return;
  const svg=d3.select("#ipc-sequence").attr("viewBox","0 0 620 290");
  const rows=history.slice(Math.max(0,position-4),position+1).map(({event},index,array)=>({
    ...event,y:28+index*54,current:index===array.length-1
  }));
  const left=62, right=558;
  svg.selectAll(".lifeline").data([left,right]).join("line").attr("class","lifeline")
    .attr("x1",x=>x).attr("x2",x=>x).attr("y1",0).attr("y2",286);
  const marks=svg.selectAll(".ipc-event").data(rows).join("g")
    .attr("class",d=>"ipc-event "+d.type+(d.current?" selected":""))
    .attr("transform",d=>"translate(0,"+d.y+")");
  marks.selectAll("line").data(d=>[d]).join("line")
    .attr("x1",left).attr("x2",right).attr("y1",15).attr("y2",15);
  marks.selectAll("path").data(d=>[d]).join("path")
    .attr("d",d=> d.type==="request" ? "M550,8 L559,15 L550,22" : "M70,8 L61,15 L70,22");
  marks.selectAll("text").data(d=>[d]).join("text").attr("x",310).attr("y",6)
    .attr("text-anchor","middle").text(d=>d.operation+(d.type==="response"?" reply":" request"));
  svg.selectAll(".ipc-empty").data(rows.length?[]:["The sequence appears here as you step through it."])
    .join("text").attr("class","ipc-empty").attr("x",310).attr("y",140)
    .attr("text-anchor","middle").text(d=>d);
}

function apply(record, flashEvent) {
  if (record.line) {
    model.raw.push(record.line);
    if (model.raw.length > 250) model.raw.shift();
  }
  const e = record.event;
  if (!e) { if (record.line) model.unknown++; return; }
  model.events++;
  switch(e.type) {
    case "identity":
      Object.assign(model.ids, e); break;
    case "platform":
      Object.assign(model.platform, e); break;
    case "policy":
      model.ids.policy = e.service >= 0 ? e.service : null; break;
    case "stage":
      model.stage = e.stage; break;
    case "request":
    case "response":
      model.history.push(record);
      if (e.type === "response" && e.operation === "SUBMIT" && e.rc === 0) model.submitted++;
      break;
    case "worker": {
      if (!model.ids.tids.includes(e.tid)) break;
      const previous = model.byTid.get(e.tid);
      if (previous && (previous.elapsed > e.elapsed || previous.batches > e.batches ||
          (e.delta !== null && e.delta !== e.batches - previous.batches) ||
          (previous.cpu != null && e.cpu != null && previous.cpu > e.cpu))) {
        model.errors++;
        break;
      }
      model.byTid.set(e.tid,e);
      if (!model.samples.has(e.tid)) model.samples.set(e.tid,[]);
      model.samples.get(e.tid).push(e);
      break;
    }
    case "switches":
      model.byTid.set(e.tid,{...model.byTid.get(e.tid), switches:e}); break;
    case "job":
      model.jobs.set(e.job,e);
      if (e.state==="running") model.running=e.job;
      else if (model.running===e.job) model.running=null;
      break;
    case "poll":
      model.polls.set(e.requested,e); break;
    case "checks": model.checks=e; break;
    case "reaped": model.reaped=e.ok; break;
    case "exit": model.exit=e.code; break;
    case "queue": model.retained=e.retained; break;
    case "error": model.errors++; break;
  }
}

function graph() {
  const view=held||model;
  const cv=$("progress-chart"), rect=cv.getBoundingClientRect();
  if (!rect.width || !rect.height) return;
  const ratio=window.devicePixelRatio || 1;
  cv.width=Math.round(rect.width*ratio); cv.height=Math.round(rect.height*ratio);
  const ctx=cv.getContext("2d"); ctx.scale(ratio,ratio);
  const columns=rect.width>=540 ? 2 : 1;
  const panelWidth=rect.width/columns;
  const panelHeight=rect.height/(2/columns);
  const all=[...view.samples.values()].flat();
  const xMax=Math.max(1000, Math.ceil(Math.max(0,...all.map(p=>p.elapsed))/1000)*1000);
  const largest=Math.max(0,...all.map(p=>p.batches));
  const yMax=Math.max(10,Math.ceil(largest/10)*10);
  ctx.font="14px Segoe UI, Arial"; ctx.fillStyle="#4a6057";
  [0,1].forEach(i => {
    const tid=view.ids.tids[i];
    const points=view.samples.get(tid) || [];
    const color=i===0?"#225fc2":"#087969";
    const left=(i%columns)*panelWidth;
    const panelTop=Math.floor(i/columns)*panelHeight;
    const axisLeft=ctx.measureText(num(yMax)).width+14;
    const axisRight=ctx.measureText((xMax/1000).toFixed(1)+" s").width/2+10;
    const plot={x:left+axisLeft,w:Math.max(1,panelWidth-axisLeft-axisRight),h:panelHeight-52};
    const top=panelTop+26;
    ctx.fillStyle=color;
    ctx.textAlign="center";
    ctx.fillText(i===0?"Worker A":"Worker B",left+panelWidth/2,panelTop+15);
    ctx.fillStyle="#4a6057";
    for (let tick=0;tick<=4;tick++) {
      const x=plot.x+plot.w*tick/4;
      ctx.strokeStyle="#d3d9d1";ctx.lineWidth=1;
      ctx.beginPath();ctx.moveTo(x,top);ctx.lineTo(x,top+plot.h);ctx.stroke();
      ctx.fillText((xMax*tick/4000).toFixed(tick===0?0:1)+" s",x,top+plot.h+19);
    }
    ctx.textAlign="right";
    for (const [label,y] of [[num(yMax),top],["0",top+plot.h]]) {
      ctx.strokeStyle="#d3d9d1";ctx.lineWidth=1;
      ctx.beginPath();ctx.moveTo(plot.x,y);ctx.lineTo(plot.x+plot.w,y);ctx.stroke();
      ctx.fillText(label,plot.x-6,y+4);
    }
    if (!points.length) {
      ctx.textAlign="center";
      ctx.fillText("Awaiting observations",plot.x+plot.w/2,top+plot.h/2);
      return;
    }
    ctx.strokeStyle=color; ctx.fillStyle=color; ctx.lineWidth=2;
    ctx.beginPath();
    points.forEach((p,j) => {
      const x=plot.x+plot.w*p.elapsed/xMax, y=top+plot.h*(1-p.batches/yMax);
      if (j===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
    });
    ctx.stroke();
    points.forEach(p => {
      ctx.beginPath();
      ctx.arc(plot.x+plot.w*p.elapsed/xMax,top+plot.h*(1-p.batches/yMax),
        points.length<12?3:1.6,0,Math.PI*2);
      ctx.fill();
    });
  });
}

function showStage(n) {
  if(shownStage!==n) window.scrollTo(0,0);
  shownStage=n;
  document.querySelectorAll(".stage").forEach(el => { el.hidden=Number(el.dataset.stage)!==n; });
  [...$("stages").children].forEach((el,i) => {
    if(i===n) el.setAttribute("aria-current","step"); else el.removeAttribute("aria-current");
    el.disabled=!replay&&!status?.connected&&status?.source!=="live";
  });
  $("previous").disabled=!replay||n===0;
  $("next").disabled=!replay||n===stages.length-1;
  set("stage-indicator",(n+1)+" / "+stages.length+" · "+stages[n]);
  document.querySelector('.stage[data-stage="'+n+'"] .heading').after($("guide"));
}

const ipcOperations = {
  SUBMIT: ["Prime limit", "Deadline (ms)", "Submit a prime-count job"],
  STATUS: ["Job ID", "Argument 2", "Query job state"],
  CANCEL: ["Job ID", "Argument 2", "Request job cancellation"],
  COLLECT: ["Job ID", "Consume flag", "Collect a job result"],
  LIVE: ["Sample duration (s)", "Argument 2", "Request live worker observations"],
  INFO: ["Argument 1", "Argument 2", "Query service information"]
};

function paintIPC() {
  const view=held||model;
  const history=view.history;
  const pinned=!replay&&selectedIPC!==null;
  const position=pinned?history.findIndex(row=>row.id===selectedIPC):history.length-1;
  const row=history[position], event=row?.event;
  const request=event?.type==="request";
  const client="Client"+(view.ids.client==null?"":" (PID "+view.ids.client+")");
  const service="Service"+(view.ids.service==null?"":" (PID "+view.ids.service+")");
  set("ipc-caption",event?(request?client+" → "+service:service+" → "+client):"Awaiting IPC telemetry");
  set("operation",event?(request?"Request · ":"Reply · ")+event.operation:"No message selected");
  const [first,second,meaning]=ipcOperations[event?.operation]??["Argument 1","Argument 2",""];
  set("ipc-meaning",meaning);
  set("ipc-result",event?(request?first+" "+num(event.arg1)+" · "+second+" "+num(event.arg2):
    "Return code "+num(event.rc)+" · "+num(event.rtt)+" µs round trip"):"");
  const preceding=history[position-1]?.event;
  set("ipc-pair",event?.type==="response"&&preceding?.type==="request"&&
    preceding.operation===event.operation?"Follows message "+position+" · observed order":"");
  $("ipc-result").className=event?.type==="response"&&event.rc!==0?"error":"";
  $("ipc-raw").hidden=!row?.line;
  set("ipc-line",row?.line??"");
  $("ipc-return").hidden=!pinned;
  set("ipc-follow",replay?"Replay":pinned?
    "Inspecting · "+Math.max(0,model.history.length-position-1)+" newer IPC messages":"Following live");
  if(!replay) {
    $("ipc-steps").hidden=false;
    $("ipc-continue").hidden=true;
    set("ipc-progress",history.length?(position+1)+" / "+history.length+" messages":"No messages");
    $("ipc-prev").disabled=position<=0;
    $("ipc-next").disabled=position>=history.length-1;
  }
  const list=$("ipc-history");
  const rows=replay?replay.rows.slice(replay.cuts[1],replay.cuts[2])
    .filter(item=>["request","response"].includes(item.event?.type)):history;
  if(renderedHistory?.source!==(replay||history)||renderedHistory?.count!==rows.length) {
    const scroll=list.scrollTop;
    list.replaceChildren(...rows.map((item,index)=>{
      const entry=document.createElement("li"), button=document.createElement("button");
      button.textContent=(index+1)+" · "+item.event.operation+
        (item.event.type==="request"?" request":" reply");
      button.dataset.id=item.id;
      button.onclick=()=>{
        if(replay) renderPrefix(replay.reveal(item.id));
        else { selectedIPC=item.id; paintIPC(); }
      };
      entry.append(button);
      return entry;
    }));
    list.scrollTop=scroll;
    renderedHistory={source:replay||history,count:rows.length};
  }
  for(const button of list.querySelectorAll("button")) {
    if(button.dataset.id===String(row?.id)) button.setAttribute("aria-current","true");
    else button.removeAttribute("aria-current");
  }
  drawIPC(history,position);
}

function paint() {
  $("cpu-turns").hidden=source!=="synthetic";
  const p=model.platform, ids=model.ids;
  set("kernel",p.release ?? "—"); set("arch",p.arch ?? "—"); set("cpus",p.cpus ?? ids.cpus ?? "—");
  set("policy",ids.policy===0?"SCHED_OTHER":ids.policy ?? "—");
  set("client","PID "+(ids.client ?? "—")); set("service","PID "+(ids.service ?? "—"));
  set("platform-client",ids.client ?? "—"); set("platform-service",ids.service ?? "—");
  set("platform-workers",ids.tids.join(" / ") || "—");
  const failed=model.errors || (model.checks && !model.checks.ok) || model.reaped===false ||
    (model.exit!=null && model.exit!==0);
  const passed=model.checks?.ok && model.reaped && model.exit===0;
  const verified=model.checks?.ok && model.reaped;
  const incomplete=replay ? replay.index>=replay.rows.length : status&&!status.running&&
    (status.status.startsWith("Run incomplete")||(status.source==="live"&&!status.connected));
  const result=failed?"Check failed":passed?"Passed":verified?"Checks passed · exit unobserved":
    model.events?(incomplete?"Incomplete":"In progress"):"Awaiting data";
  set("result",result); $("result").className=failed?"error":passed?"success":"";
  $("closing").hidden=model.exit==null&&model.reaped==null;
  $("closing").className="closing "+(failed?"error":passed?"success":"");
  set("closing",
      (model.exit==null?"Exit unobserved":"Exit code "+model.exit)+" · "+
      (model.reaped==null?"service reaping unobserved":model.reaped?"service reaped":"service reaping failed"));
  const summary=[["Elapsed",model.checks?.elapsed==null?"—":(model.checks.elapsed/1000).toFixed(3)+" s"],
    ["Retained jobs",num(model.retained)],["Service reaped",model.reaped==null?"—":model.reaped?"Yes":"No"],
    ["Exit code",num(model.exit)]];
  $("final-list").replaceChildren(...summary.map(([k,v])=>{
    const item=document.createElement("p"); item.textContent=k+" · "+v; return item;
  }));
  paintIPC();
  set("submitted","Submit replies: "+(model.submitted || "—"));
  set("running","Active status: "+(model.running==null?"—":"job "+model.running));
  set("queue","Retained "+num(model.retained));
  const jobRows=[...model.jobs.values()].slice(-5).reverse().map(job => {
    const li=document.createElement("li"), left=document.createElement("span"), right=document.createElement("b");
    left.textContent="Job "+job.job;
    right.textContent=job.state+(job.state==="done"&&job.primes!=null?" · "+num(job.primes)+" primes":"");
    right.className=stateColors[job.state] || ""; li.append(left,right); return li;
  });
  if (!jobRows.length) {
    const li=document.createElement("li"); li.className="muted"; li.textContent="No job events yet"; jobRows.push(li);
  }
  $("jobs").replaceChildren(...jobRows);
  ["a","b"].forEach((id,i) => {
    const tid=ids.tids[i], worker=model.byTid.get(tid) || {}, s=worker.switches;
    set(id+"-tid",tid ?? "—"); set(id+"-batches",num(worker.batches));
    set(id+"-delta",worker.delta==null?"—":"+"+num(worker.delta));
    set(id+"-cpu",worker.cpu==null?"—":num(worker.cpu)+" ms"); set(id+"-state",worker.state ?? "—");
    set(id+"-switches",s ? "Voluntary "+num(s.voluntary)+" / involuntary "+num(s.involuntary) : "—");
  });
  const all=[...model.samples.values()].flat();
  set("window",all.length ? (Math.max(...all.map(v=>v.elapsed))/1000).toFixed(2)+" s observed":"No samples");
  const requests=[5,10,25,100,500];
  $("poll-grid").replaceChildren(...requests.map(request => {
    const p=model.polls.get(request), box=document.createElement("div"), title=document.createElement("strong");
    box.className="timeout"; box.dataset.requested=request; title.textContent=request+" ms"; box.append(title);
    const bars=document.createElement("div");
    for (const [label,value] of [["Requested",request],["Observed",p ? p.elapsed/1000:null]]) {
      const bar=document.createElement("progress"); bar.max=Math.max(request,value||0,p?.elapsed/1000||0);
      bar.value=value ?? 0; bar.setAttribute("aria-label",label+" wait"); bars.append(bar);
    }
    box.append(bars);
    const detail=document.createElement("span"), over=document.createElement("span");
    detail.textContent=p ? (p.elapsed/1000).toFixed(3)+" ms" : "—";
    over.textContent=p ? (p.overshoot>=0?"+":"")+num(p.overshoot)+" µs" : "—";
    if(p&&(p.rc!==0||p.flags!==0)) detail.className="error";
    box.append(detail,over); return box;
  }));
  const stats=[...model.polls.values()].map(x=>x.requested+" ms → rc "+x.rc+", flags "+x.flags+", EINTR "+x.eintr);
  set("details",(source==="documented"?"Reconstructed excerpt from the committed measurement summary. Replay pacing is illustrative. ":"")+
    model.events+" parsed events · "+model.unknown+" diagnostic or unparsed lines"+
    (stats.length ? " · "+stats.join(" | "):"") + (model.reaped!=null?" · Child reaped: "+(model.reaped?"yes":"no"):""));
  set("raw",model.raw.join("\n"));
  graph();
}

const names={synthetic:"Synthetic fixture", documented:"Documented measurements · replay",
             recorded:"Recorded replay", live:"Live FPGA UART", disconnected:"Disconnected"};
const stageForLive = {1:1,2:2,3:2,4:2};

function replaySettings() {
  replay.autoPause=$("hold").checked;
}

function replayState() {
  const examining=replay?.stage===1;
  $("ipc-steps").hidden=!examining;
  if(examining) {
    const messages=replay.rows.slice(replay.cuts[1],replay.cuts[2])
      .filter(row=>["request","response"].includes(row.event?.type));
    const n=messages.filter(row=>row.id<=replay.index).length;
    set("ipc-progress",messages.length?n+" / "+messages.length+" messages":"No IPC messages in this recording");
    $("ipc-prev").disabled=replay.playing||n===0;
    $("ipc-next").disabled=replay.playing||n===messages.length;
    $("ipc-continue").hidden=n!==messages.length||replay.playing;
  }
  set("play",replay?.playing?"Pause":replay?.index>=replay?.rows.length?"Play again":
    replay?.stage===0?"Play":"Resume");
  if (!replay) return;
  const progress=(replay.time/1000).toFixed(1)+" s replay";
  set("connection",replay.playing?"Playing · "+progress:
    replay.index>=replay.rows.length?"Replay complete":"Paused · "+progress);
  drawGuide();
}

// Ordered worker turns for the illustration. Each checkpoint reveals two more.
const simulatedTurns=["A","B","A","B","A","B","A","B","A","B"];

function drawSimulatedTurns(checkpoint) {
  const count=Math.min(simulatedTurns.length,2*(Math.max(0,checkpoint)+1));
  const body=$("cpu-tasks");
  if (body.rows.length===count) return;
  const rows=simulatedTurns.slice(0,count).map((worker,index)=>{
    const row=document.createElement("tr");
    const turn=document.createElement("th");
    turn.scope="row";
    turn.textContent=index+1;
    row.append(turn);
    for (const name of ["A","B"]) {
      const cell=row.insertCell();
      cell.textContent=name===worker ? "Working" : "—";
      if (name===worker) cell.className="turn-"+name.toLowerCase();
    }
    return row;
  });
  body.replaceChildren(...rows);
  const scroll=$("cpu-turn-scroll");
  scroll.scrollTop=scroll.scrollHeight;
}

function drawGuide() {
  const enabled=replay&&guided&&!replay.playing&&replay.stage!==1;
  $("guide").hidden=!enabled;
  const showTurns=source==="synthetic" && replay?.stage===2;
  if(!enabled && !showTurns) return;
  const steps=replay.walkthrough();
  const selected=steps.findLastIndex(index=>index<=replay.index);
  if(showTurns) drawSimulatedTurns(selected);
  if(!enabled) return;
  const index=steps[selected];
  const event=index==null?null:replay.rows[index-1]?.event;
  const observed=model.byTid;
  const workers=model.ids.tids.map(tid=>observed.get(tid));
  let title, detail;
  switch(replay.stage) {
    case 0:
      title=event?.type==="identity"?"Find the two processes and two threads":"Start with the environment";
      detail="The online CPU count tells you how many CPUs Linux reports. PIDs identify processes. Worker IDs identify threads inside the service.";
      break;
    case 2:
      if(["checks","reaped","exit"].includes(event?.type)) {
        title="Close with the run result";
        detail="The status below records the application exit and whether the client reaped the service. The engineering details are available for questions.";
      } else if(event?.type==="switches") {
        title="Use the switch counts as supporting evidence";
        detail="Open Technical details to compare both threads’ context-switch totals. The counters record how often each thread switched, but cannot tell which thread ran next.";
      } else {
        if (selected<=0 && source==="synthetic") {
          title="Read the simulated CPU turns from left to right";
          detail="Each row shows which worker is on the CPU. Next observation adds two rows to the same table. Scroll up to revisit earlier turns.";
          break;
        }
        title=selected<=0?"Find the two workers":"Look for progress in both charts";
        const previous=new Map();
        for (const row of replay.rows.slice(replay.cuts[2],steps[selected-1] ?? replay.cuts[2])) {
          if (row.event?.type==="worker") previous.set(row.event.tid,row.event.batches);
        }
        const gains=workers.map(w=>w?.batches-previous.get(w?.tid));
        detail=gains.every(gain=>gain>0) && gains.length===2 ?
          "Since the previous checkpoint, A completed "+num(gains[0])+" more batches and B completed "+num(gains[1])+
          ". Both advanced during this interval." +
          (Number(model.platform.cpus ?? model.ids.cpus)===1 ? " With one online CPU, the threads had to take turns." : "") :
          "Each dot is a separate STATUS reply. Use the matching time axes to see whether both totals rise over the same interval.";
      }
      break;
  }
  set("guide-title",title);
  set("guide-text",steps.length?detail:"This source has no detailed observations for this stage.");
  set("guide-progress",steps.length?(selected+1)+" / "+steps.length:"");
  $("guide-next").disabled=!steps.length||selected>=steps.length-1;
  $("guide-back").disabled=selected<=0;
}

function renderPrefix(rows) {
  model=empty();
  rows.forEach(record=>apply(record,false));
  showStage(replay.stage);
  paint();
  replayState();
}
function rebuild(stage) {
  guided=true;
  const rows=replay.seek(stage,stage===1);
  const first=replay.walkthrough()[0];
  renderPrefix(stage!==1&&first!==undefined?replay.reveal(first):rows);
}
function stepIPC(direction) {
  if(!replay) {
    const history=(held||model).history;
    const current=selectedIPC===null?history.length-1:history.findIndex(row=>row.id===selectedIPC);
    const next=history[current+direction];
    if(next) { selectedIPC=next.id; paintIPC(); }
    return;
  }
  if(replay.stage!==1) return;
  const prefix=replay.ipcStep(direction);
  if(prefix) {
    renderPrefix(prefix);
  }
}

async function loadReplay(name,autoplay=false) {
  const request=++replayRequest;
  loading=true;
  $("play").disabled=true;
  try {
    const response=await fetch("/api/replay?source="+encodeURIComponent(name));
    const rows=await response.json();
    if (!response.ok) throw new Error(rows.error);
    if(request!==replayRequest) return;
    source=name;
    held=null; buffered=0; set("freeze","Pause display");
    replay=new Replay(rows,Number($("speed").value));
    replaySettings();
    $("source").dataset.source=source;
    set("source",names[source]);
    note("");
    rebuild(0);
    if(autoplay) { replay.play(performance.now()); replayState(); }
  } catch(error) {
    note(error.message);
  } finally {
    if(request===replayRequest) { loading=false; $("play").disabled=false; }
  }
}

function replayFrame() {
  if(replay?.playing) {
    const before=replay.stage;
    const rows=replay.tick(performance.now());
    for(const row of rows) apply(row,replay.stage===1);
    if(before!==replay.stage||rows.length) { showStage(replay.stage); paint(); }
    replayState();
  }
  requestAnimationFrame(replayFrame);
}

async function tick() {
  try {
    const r=await fetch("/api/state?epoch="+epoch+"&after="+cursor);
    if (!r.ok) throw new Error("Local server unavailable");
    const previous=status?.status;
    status=await r.json();
    $("scheduler-link").hidden = !status.schedulerTrace;
    if (!replay && status.reset) {
      const retainedIPC=status.epoch===epoch?model.history:[];
      model=empty();
      model.history=retainedIPC.filter(row=>row.id<(status.events[0]?.id??Infinity));
      if(status.epoch!==epoch) {
        selectedIPC=null; held=null; buffered=0;
        set("freeze","Pause display");
      }
      if(!held&&selectedIPC===null) showStage(0);
    }
    epoch=status.epoch; cursor=status.cursor;
    if (!replay) {
      const before=model.stage;
      status.events.forEach(record=>apply(record,!held&&!status.reset));
      if (held) buffered+=status.events.length;
      else if(selectedIPC===null && model.stage!==before && stageForLive[model.stage]!=null) showStage(stageForLive[model.stage]);
      const stale=status.source==="live"&&status.running&&status.age!=null&&status.age>20;
      const waiting=status.source==="live"&&status.running&&status.age==null;
      source=status.source;
      set("source",source==="live"&&!status.connected?"Live data · disconnected":stale?"Live data · stale":names[source]);
      $("source").dataset.source=source;
      set("connection",held?"Display paused · "+buffered+" new UART lines · "+status.status:
        stale?"No UART input for "+status.age+" s":waiting?"Waiting for first UART line":status.status);
      if (!held && (status.events.length||status.reset||previous!==status.status)) paint();
      else if(held&&status.events.length) paintIPC();
    }
    $("live").hidden=!status.live_enabled;
    $("advance").hidden=!status.step;
    $("connect").disabled=status.connected;
    $("disconnect").disabled=!status.connected;
    $("start").disabled=!status.connected||!status.startable||!$("confirm").checked;
    $("play").disabled=status.connected||loading;
    $("restart").disabled=status.connected||loading;
    for(const id of ["replay-label","speed-label","hold-label","play","restart"]) $(id).hidden=status.connected;
    $("freeze").hidden=!status.connected&&!held;
    if (!replay && status.connected && !held) showStage(shownStage);
    if (status.profiles.includes("recorded") && !$("replay").querySelector('[value="recorded"]')) {
      $("replay").add(new Option("Local recording","recorded"));
    }
    if (!initialized) {
      initialized=true;
      if(!status.connected&&status.source==="disconnected"&&!loading) loadReplay($("replay").value);
    }
  } catch {
    if(!replay) {
      set("connection","Local server disconnected · displayed values may be stale");
      set("source","Dashboard disconnected");
    }
    $("advance").hidden=true;
    $("start").disabled=true;
  } finally { setTimeout(tick,200); }
}


async function control(action, data={}) {
  try {
    const r=await fetch("/api/control",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({action,...data})});
    const j=await r.json();
    note(r.ok?"":j.error);
  } catch { note("Could not reach the local dashboard server."); }
}
function selectStage(stage) {
  if(replay) rebuild(stage);
  else if(!held) { showStage(stage); paint(); }
}
stages.forEach((title,i)=>{
  const button=document.createElement("button");
  button.textContent=(i+1)+". "+title;
  button.onclick=()=>selectStage(i);
  $("stages").append(button);
});
$("previous").onclick=()=>selectStage(shownStage-1);
$("next").onclick=()=>selectStage(shownStage+1);
$("ipc-prev").onclick=()=>stepIPC(-1);
$("ipc-next").onclick=()=>stepIPC(1);
$("ipc-return").onclick=()=>{
  selectedIPC=null;
  if(!held) showStage(stageForLive[model.stage]??0);
  paintIPC();
};
function guideStep(delta) {
  const steps=replay.walkthrough();
  const selected=steps.findLastIndex(index=>index<=replay.index);
  const next=steps[selected+delta];
  if(next!==undefined) renderPrefix(replay.reveal(next));
}
$("guide-next").onclick=()=>guideStep(1);
$("guide-back").onclick=()=>guideStep(-1);
$("open-ipc").onclick=()=>selectStage(1);
$("ipc-continue").onclick=()=>selectStage(2);
document.addEventListener("keydown",event=>{
  if(replay?.stage!==1||replay.playing||event.altKey||event.ctrlKey||event.metaKey||
     event.target.closest("input, select, textarea, [contenteditable]")) return;
  if(event.key==="ArrowLeft"||event.key==="ArrowRight") {
    event.preventDefault();
    stepIPC(event.key==="ArrowLeft"?-1:1);
  }
});
$("replay").onchange=()=>loadReplay($("replay").value);
$("restart").onclick=()=>replay?rebuild(0):loadReplay($("replay").value);
$("hold").onchange=()=>{if(replay) replaySettings();};
$("speed").onchange=()=>{
  if(!replay) return;
  replay.setSpeed(Number($("speed").value),performance.now()).forEach(r=>apply(r,false));
  showStage(replay.stage); replayState(); paint();
};
$("play").onclick=()=>{
  if(!replay) { loadReplay($("replay").value,true); return; }
  if(replay.playing) replay.pause(performance.now()).forEach(r=>apply(r,false));
  else {
    if(replay.index>=replay.rows.length) rebuild(0);
    guided=false;
    replay.play(performance.now());
  }
  showStage(replay.stage); replayState(); paint();
};
$("freeze").onclick=()=>{
  if(held) {
    held=null; buffered=0;
    if(selectedIPC===null) showStage(stageForLive[model.stage]??0);
    paint();
    set("freeze","Pause display");
  } else {
    held=model; model=structuredClone(model); buffered=0;
    set("freeze","Return to live");
    set("connection","Display paused · UART capture continues");
  }
};
$("connect").onclick=()=>{
  replayRequest++; loading=false; replay=null; held=null;
  $("guide").hidden=true;
  model=empty(); selectedIPC=null; epoch=-1; showStage(0); paint();
  control("connect");
};
$("disconnect").onclick=()=>control("disconnect");
$("advance").onclick=()=>control("advance");
$("start").onclick=()=>{
  held=null; buffered=0; set("freeze","Pause display");
  control("start",{confirmed:$("confirm").checked,path:$("path").value,profile:$("profile").value});
};
$("fullscreen").onclick=async()=> {
  try { await (document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()); }
  catch { note("Use the browser's full-screen command."); }
};
new ResizeObserver(graph).observe($("progress-chart"));
showStage(0);
paint();
tick();
requestAnimationFrame(replayFrame);
