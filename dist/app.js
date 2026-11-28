// Same native disclosure menu used by the Hanukkah website.
const languageMenu = document.querySelector('.language');
if (languageMenu) {
  document.addEventListener('click', event => {
    if (!languageMenu.contains(event.target)) languageMenu.open = false;
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && languageMenu.open) {
      languageMenu.open = false;
      languageMenu.querySelector('summary').focus();
    }
  });
}

document.querySelectorAll('form[data-donation-form]').forEach(form => {
  const input = form.querySelector('[name="sum"]');
  const options = [...form.querySelectorAll('[data-amount]')];
  const update = () => options.forEach(option => {
    option.setAttribute('aria-pressed', String(input.value !== '' && Number(option.dataset.amount) === Number(input.value)));
  });
  options.forEach(button => button.addEventListener('click', () => {
    input.value = button.dataset.amount;
    update();
  }));
  input.addEventListener('input', update);
});
// Native controls remain available without JavaScript. Enhanced cards start silently.
const schoolVideos = [...document.querySelectorAll('[data-video-card] video')];
document.querySelectorAll('[data-video-card]').forEach(card => {
  const video = card.querySelector('video');
  const button = card.querySelector('.video-play');
  const error = card.querySelector('.video-error');
  video.defaultMuted = true;
  video.muted = true;
  video.controls = false;
  button.hidden = false;
  button.addEventListener('click', async () => {
    error.hidden = true;
    video.muted = true;
    video.controls = true;
    button.hidden = true;
    try {
      await video.play();
      video.focus();
    } catch {
      button.hidden = false;
      video.controls = false;
      error.hidden = false;
    }
  });
  video.addEventListener('play', () => {
    schoolVideos.forEach(other => { if (other !== video) other.pause(); });
    button.hidden = true;
  });
  video.addEventListener('ended', () => {
    video.controls = false;
    button.hidden = false;
  });
  video.addEventListener('error', () => { error.hidden = false; });
});
document.addEventListener('visibilitychange', () => {
  if (document.hidden) schoolVideos.forEach(video => video.pause());
});

// Final word pairs are protected in the HTML, including when JavaScript is off.
// Fit oversized non-breaking phrases to narrow containers without splitting them.
(() => {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('2d');
  const selector = 'h1,h2,h3,.story-note>p,.facts>div:last-child>strong';
  function visibleText(node) {
    if (node.nodeType === Node.TEXT_NODE) return node.data;
    if (node.nodeType !== Node.ELEMENT_NODE) return '';
    if (node.tagName === 'BR') return '\n';
    return [...node.childNodes].map(visibleText).join('');
  }
  function fitFinalPairs() {
    if (!context) return;
    const elements = [...document.querySelectorAll(selector)];
    elements.forEach(element => element.style.removeProperty('font-size'));
    elements.forEach(element => {
      if (!element.getClientRects().length) return;
      const style = getComputedStyle(element);
      const available = element.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
      if (available <= 0) return;
      context.font = style.font;
      const text = visibleText(element).trim();
      const groups = style.whiteSpace === 'nowrap' ? [text] : text.split(/[ \t\r\n]+/);
      const widest = Math.max(0, ...groups.map(group => context.measureText(group).width));
      if (widest > available) {
        element.style.fontSize = Math.max(16, Math.floor(parseFloat(style.fontSize) * available / (widest * 1.05))) + 'px';
      }
    });
  }
  function fitCongressName() {
    document.querySelectorAll('.congress-name-type').forEach(container => {
      const line = container.querySelector('.congress-name-line');
      if (!line) return;
      line.style.removeProperty('transform');
      const available = container.clientWidth;
      const naturalWidth = line.getBoundingClientRect().width;
      if (available > 0 && naturalWidth > available) {
        // Preserve readable letter height when a very narrow screen needs a condensed line.
        line.style.transform = `scaleX(${available / naturalWidth})`;
      }
    });
  }
  let frame;
  const schedule = () => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      fitFinalPairs();
      fitCongressName();
    });
  };
  window.addEventListener('resize', schedule, {passive:true});
  document.fonts?.ready.then(schedule);
  schedule();
})();
