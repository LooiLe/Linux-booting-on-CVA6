export const speeds = [.25, .5, .75, 1];

export class TraceReplay {
  constructor(trace) {
    this.trace = trace;
    this.speed = .5;
    this.zoom = 1;
    this.left = 0;
    this.restart();
  }

  get span() { return this.trace.markers[1] - this.trace.markers[0]; }
  get width() { return this.span / this.zoom; }
  get current() { return this.trace.switches[this.index]; }

  restart() {
    this.playing = false;
    this.position = 0;
    this.index = -1;
  }

  offset(event) { return event.us - this.trace.markers[0]; }

  seek(position) {
    this.playing = false;
    this.position = Math.max(0, Math.min(this.span, position));
    const events = this.trace.switches;
    let first = 0, last = events.length;
    while (first < last) {
      const middle = (first + last) >>> 1;
      if (this.offset(events[middle]) <= this.position) first = middle + 1;
      else last = middle;
    }
    this.index = first - 1;
  }

  step(direction) {
    this.playing = false;
    const target = Math.max(-1, Math.min(this.trace.switches.length - 1, this.index + direction));
    this.index = target;
    this.position = this.current ? this.offset(this.current) : 0;
  }

  play(now) {
    if (this.position >= this.span) this.restart();
    this.playing = true;
    this.last = now;
  }

  tick(now) {
    if (!this.playing) return;
    const elapsed = Math.max(0, now - this.last) * 1000 * this.speed;
    this.position = Math.min(this.position + elapsed, this.span);
    this.last = now;
    while (this.index + 1 < this.trace.switches.length &&
           this.offset(this.trace.switches[this.index + 1]) <= this.position) this.index++;
    this.playing = this.position < this.span;
  }

  pause(now) {
    this.tick(now);
    this.playing = false;
  }

  setSpeed(speed, now) {
    if (!speeds.includes(speed)) return;
    this.tick(now);
    this.speed = speed;
  }

  pan(left) {
    this.left = Math.max(0, Math.min(this.span - this.width, left));
  }

  setZoom(zoom) {
    this.zoom = Math.max(1, Math.min(100, zoom));
    this.pan(this.position - this.width / 2);
  }

  focus() {
    if (this.position < this.left || this.position > this.left + this.width)
      this.pan(this.position - this.width / 2);
  }

  jumpToWorker(kind) {
    const events = this.trace.switches.slice(0, -1);
    let target = events.findIndex((row, i) => i > this.index && row.next.kind === kind);
    if (target < 0) target = events.findIndex(row => row.next.kind === kind);
    if (target < 0) return;
    this.playing = false;
    this.index = target;
    this.position = this.offset(this.current);
    this.focus();
  }
}
