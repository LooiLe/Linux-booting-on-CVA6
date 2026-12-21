import {TraceReplay} from "/trace-replay.mjs";

const $ = id => document.getElementById(id);
const set = (id, value) => { $(id).textContent = value; };
const label = {"worker-a":"Worker A", "worker-b":"Worker B", other:"Other task", idle:"Idle", partial:"Partial boundary"};
const seconds = us => (us / 1_000_000).toFixed(6) + " s";
const WIDTH = 1200;
const MARGIN = 22;
const SVG = "http://www.w3.org/2000/svg";
let replay;
let cursor;
let overviewWindow;

function svg(tag, attrs, text) {
  const node = document.createElementNS(SVG, tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

function svgX(offset, start, width) {
  return MARGIN + (offset - start) * (WIDTH - 2 * MARGIN) / width;
}

function drawLane(element, start, width, y, height) {
  const events = replay.trace.switches;
  const end = start + width;
  const segments = [];
  function add(from, to, kind, name) {
    if (to <= start || from >= end || to <= from) return;
    const left = svgX(Math.max(start, from), start, width);
    const right = svgX(Math.min(end, to), start, width);
    const segment = svg("rect", {x:left, y, width:right-left, height, class:"trace-segment "+kind});
    segment.append(svg("title", {}, name));
    segments.push(segment);
  }
  add(0, replay.offset(events[0]), "partial", "Partial interval before the first switch");
  for (let i = 1; i < events.length; i++) {
    const event = events[i - 1], endEvent = events[i];
    add(replay.offset(event), replay.offset(endEvent), event.next.kind,
        label[event.next.kind] + " · " + event.next.name + " · TID " + event.next.pid);
  }
  add(replay.offset(events.at(-1)), replay.span, "partial", "Partial interval after the last switch");
  element.replaceChildren(...segments);
}

function drawViewport() {
  const lane = $("timeline");
  const {left, width, span} = replay;
  drawLane(lane, left, width, 10, 53);
  for (let i = 0; i <= 6; i++) {
    const offset = left + width * i / 6;
    const x = svgX(offset, left, width);
    lane.append(svg("line", {x1:x, x2:x, y1:64, y2:74, stroke:"#b2c3d5"}),
                svg("text", {x, y:93, "text-anchor":i === 0 ? "start" : i === 6 ? "end" : "middle"},
                    (offset / 1_000_000).toFixed(width < 1_000_000 ? 4 : 3) + " s"));
  }
  cursor = svg("line", {class:"cursor", y1:7, y2:73});
  lane.append(cursor);
  const windowLeft = svgX(left, 0, span);
  overviewWindow.setAttribute("x", windowLeft);
  overviewWindow.setAttribute("width", svgX(left + width, 0, span) - windowLeft);
  $("pan").max = Math.round(span - width);
  $("pan").value = Math.round(left);
  $("pan").disabled = replay.zoom === 1;
  $("zoom-in").disabled = replay.zoom === 100;
  $("zoom-out").disabled = replay.zoom === 1;
  set("zoom-level", replay.zoom + "×");
}

function taskText(task) {
  return task ? task.name + " · TID " + task.pid : "—";
}

function paint() {
  const {current, index, position, trace} = replay;
  const finish = trace.switches[index + 1];
  const x = svgX(position, replay.left, replay.width);
  cursor.setAttribute("visibility", x < MARGIN || x > WIDTH - MARGIN ? "hidden" : "visible");
  cursor.setAttribute("x1", x);
  cursor.setAttribute("x2", x);
  $("scrub").value = Math.round(position);
  set("elapsed", seconds(position));
  set("play", replay.playing ? "Pause" : position >= replay.span ? "Play again" : position ? "Resume" : "Play");
  $("prev").disabled = index < 0;
  $("next").disabled = index === trace.switches.length - 1;
  set("position", current ? "Transition " + (index + 1) + " of " + trace.switches.length +
      " · mono " + seconds(current.us) : "Before the first recorded switch");
  set("task", current ? label[current.next.kind] + " · " + taskText(current.next) : "Partial capture boundary");
  set("interval", current && finish ? finish.us === current.us ? "Timestamp resolution tie" :
      "Scheduled interval " + seconds(finish.us - current.us) : "Partial interval · full duration unknown");
  set("previous-task", taskText(current?.prev));
  set("next-task", taskText(current?.next));
}

function refresh(follow = true, forceDraw = false) {
  const oldLeft = replay.left;
  if (follow) replay.focus();
  if (forceDraw || oldLeft !== replay.left) drawViewport();
  paint();
}

function pointerFraction(element, event) {
  const bounds = element.getBoundingClientRect();
  const x = (event.clientX - bounds.left) * WIDTH / bounds.width;
  return Math.max(0, Math.min(1, (x - MARGIN) / (WIDTH - 2 * MARGIN)));
}

function evidence(trace) {
  const losses = Object.entries(trace.loss).map(([key, count]) => key + " " + count).join(" · ");
  set("trace-summary", trace.switches.length + " switches · " + (trace.switches.length - 1) +
      " complete intervals · " + seconds(replay.span) + " captured · " +
      (Object.values(trace.loss).every(n => n === 0) ? "Zero recorded loss" : losses));
  for (const [id, key] of [["a","worker-a"],["b","worker-b"],["other","other"],["idle","idle"]])
    set("total-" + id, seconds(trace.totals[key]));
  const rows = [["Kernel", trace.kernel], ["Trace clock", trace.clock], ["CPU", trace.cpu],
    ["Worker TIDs", trace.workers.join(" / ")], ["Stored / written", trace.entries + " / " + trace.entries],
    ["Buffer per CPU", trace.bufferKiB + " KiB"], ["Loss counters", losses],
    ["Complete interval coverage", seconds(replay.span - trace.partial[0] - trace.partial[1])],
    ["Partial boundaries", trace.partial.map(seconds).join(" / ")], ["Equal timestamp intervals", trace.ties],
    ["Raw trace SHA-256", trace.traceSha256], ["FIT SHA-256", trace.provenance.fit_sha256],
    ["Kernel config SHA-256", trace.provenance.config_sha256], ["ELF SHA-256", trace.provenance.elf_sha256]];
  for (const [name, value] of rows) {
    const term = document.createElement("dt"), detail = document.createElement("dd");
    term.textContent = name;
    detail.textContent = value;
    $("metadata").append(term, detail);
  }
}

function controls() {
  $("play").onclick = () => {
    const now = performance.now();
    if (replay.playing) replay.pause(now);
    else replay.play(now);
    refresh();
  };
  $("restart").onclick = () => { replay.restart(); refresh(); };
  $("speed").onchange = event => { replay.setSpeed(Number(event.target.value), performance.now()); refresh(); };
  $("next").onclick = () => { replay.step(1); refresh(); };
  $("prev").onclick = () => { replay.step(-1); refresh(); };
  $("scrub").oninput = event => { replay.seek(Number(event.target.value)); refresh(); };
  $("pan").oninput = event => { replay.pan(Number(event.target.value)); refresh(false, true); };
  $("zoom-in").onclick = () => { replay.setZoom(replay.zoom * 2); refresh(false, true); };
  $("zoom-out").onclick = () => { replay.setZoom(replay.zoom / 2); refresh(false, true); };
  $("overview-reset").onclick = () => { replay.setZoom(1); refresh(false, true); };
  $("worker-a").onclick = () => { replay.jumpToWorker("worker-a"); refresh(false, true); };
  $("worker-b").onclick = () => { replay.jumpToWorker("worker-b"); refresh(false, true); };
  $("timeline").onclick = event => {
    replay.seek(replay.left + replay.width * pointerFraction($("timeline"), event));
    refresh();
  };
  $("overview").onclick = event => {
    const offset = replay.span * pointerFraction($("overview"), event);
    if (replay.zoom === 1) replay.seek(offset);
    else replay.pan(offset - replay.width / 2);
    refresh(false, true);
  };
  document.addEventListener("keydown", event => {
    if (event.target.closest("input, select, button, a, summary")) return;
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      replay.step(event.key === "ArrowRight" ? 1 : -1);
      refresh();
    }
  });
}

function frame(now) {
  if (replay.playing) { replay.tick(now); refresh(); }
  requestAnimationFrame(frame);
}

$("fullscreen").onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch {
    set("fullscreen", "Use browser F11");
  }
};
document.addEventListener("fullscreenchange", () => {
  set("fullscreen", document.fullscreenElement ? "Exit full screen" : "Full screen");
});

try {
  const response = await fetch("/api/scheduler-trace");
  const trace = await response.json();
  if (!response.ok) throw new Error(trace.error);
  if (trace.version !== 1 || trace.experiment !== "DEMO-002D") throw new Error("Unsupported scheduler replay format.");
  replay = new TraceReplay(trace);
  $("scrub").max = replay.span;
  drawLane($("overview"), 0, replay.span, 5, 32);
  overviewWindow = svg("rect", {class:"window", y:2, height:38});
  $("overview").append(overviewWindow);
  evidence(trace);
  controls();
  refresh(false, true);
  $("trace").hidden = false;
  requestAnimationFrame(frame);
} catch (error) {
  set("trace-error", error.message);
  $("trace-error").hidden = false;
}
