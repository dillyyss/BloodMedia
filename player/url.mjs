export function embedUrl(id) {
  if (typeof id !== 'string' || id.length !== 11 || !/^[A-Za-z0-9_-]{11}$/.test(id)) {
    throw new TypeError('Expected an 11-character YouTube video ID.');
  }
  return 'https://www.youtube-nocookie.com/embed/' + id + '?playsinline=1';
}
