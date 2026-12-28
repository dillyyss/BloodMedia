import assert from 'node:assert/strict';
import {embedUrl} from '../player/url.mjs';
const url = new URL(embedUrl('M7lc1UVf-VE'));
assert.equal(url.origin, 'https://www.youtube-nocookie.com');
assert.equal(url.pathname, '/embed/M7lc1UVf-VE');
assert.equal(url.searchParams.has('autoplay'), false);
for (const value of [null, '', 'https://youtu.be/M7lc1UVf-VE', '1234567890/', '1234567890?', '12345678901\n', '../abcd1234']) {
  assert.throws(() => embedUrl(value), TypeError);
}
console.log('Player URL checks passed');
