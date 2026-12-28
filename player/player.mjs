import {embedUrl} from './url.mjs';
const surface = document.querySelector('#surface');
const status = document.querySelector('[role=status]');
const input = document.querySelector('input');
const stop = () => {
  surface.replaceChildren();
  status.textContent = '';
};
document.querySelector('#stop').addEventListener('click', stop);
document.querySelector('form').addEventListener('submit', event => {
  event.preventDefault();
  stop();
  if (surface.clientWidth < 200) {
    status.textContent = 'Widen this window to show the player.';
    return;
  }
  const frame = document.createElement('iframe');
  frame.title = 'YouTube video player';
  frame.referrerPolicy = 'strict-origin-when-cross-origin';
  frame.allow = 'encrypted-media; picture-in-picture; fullscreen';
  frame.allowFullscreen = true;
  frame.src = embedUrl(input.value);
  surface.replaceChildren(frame);
});
new ResizeObserver(() => {
  if (surface.clientWidth < 200 && surface.childElementCount) stop();
}).observe(surface);
