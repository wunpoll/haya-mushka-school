const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('dist/app.js', 'utf8');
const start = source.indexOf('const schoolVideos =');
const end = source.indexOf('// Final word pairs', start);
assert(start >= 0 && end > start);
function target(extra = {}) {
  const events = {};
  return Object.assign({
    hidden: true,
    addEventListener(name, callback) { events[name] = callback; },
    async fire(name) { if (events[name]) return events[name](); }
  }, extra);
}
function card() {
  const video = target({
    muted: false, defaultMuted: false, controls: true, paused: true,
    async play() {
      assert.equal(this.muted, true, 'Playback must begin muted');
      if (this.fail) throw Error('Media unavailable');
      this.paused = false;
      await this.fire('play');
    },
    pause() { this.paused = true; },
    focus() {}
  });
  const button = target();
  const error = target();
  return {video, button, error, querySelector(selector) {
    return {'video':video, '.video-play':button, '.video-error':error}[selector];
  }};
}
(async () => {
  const cards = [card(), card()];
  const document = target({hidden:false, querySelectorAll(selector) {
    return selector === '[data-video-card] video' ? cards.map(x => x.video) : cards;
  }});
  vm.runInNewContext(source.slice(start,end), {document});
  cards.forEach(({video,button}) => {
    assert(video.muted && video.defaultMuted && video.paused);
    assert.equal(button.hidden,false);
    assert.equal(video.controls,false);
  });
  await cards[0].button.fire('click');
  assert.equal(cards[0].video.paused,false);
  assert(cards[0].button.hidden && cards[0].video.controls);
  await cards[1].button.fire('click');
  assert.equal(cards[0].video.paused,true);
  assert.equal(cards[1].video.paused,false);
  document.hidden = true;
  await document.fire('visibilitychange');
  assert(cards.every(x => x.video.paused));
  await cards[1].video.fire('ended');
  assert.equal(cards[1].button.hidden,false);
  cards[0].video.fail = true;
  await cards[0].button.fire('click');
  assert.equal(cards[0].error.hidden,false);
  assert.equal(cards[0].button.hidden,false);
  cards[0].video.fail = false;
  await cards[0].button.fire('click');
  assert.equal(cards[0].error.hidden,true);
  console.log('PASS muted defaults, click-only playback, one active clip, background pause, replay and error recovery');
})().catch(error => { console.error(error); process.exitCode=1; });
