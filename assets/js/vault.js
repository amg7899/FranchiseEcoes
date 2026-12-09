// The Defense area (/defense/, /bg/defense/): the content is encrypted in the page (tools/defense.py) and opens
// only with the access code: PBKDF2-SHA256 derives the AES-GCM key from the code, Web Crypto decrypts it here.
// Its photos are encrypted files beside the page (vault-1.bin, ...: IV + ciphertext, the file name as associated
// data), fetched and decrypted with the same key once the content is open, so the gate page stays small.
// A right code is kept for this tab only (sessionStorage), so both languages open without typing it again;
// "Lock" forgets it. Texts come from data-* on the form, so EN and BG differ only in the markup.

// The gate's photo screen (2026-12-09): two photos, one at a time; the next one is wiped in behind a scan line
// and the blurred light behind the screen follows it. They change on their own only without reduced motion:
// the bar of the photo on screen fills in 7 s (a CSS animation, paused on hover, on focus and by the pause
// button) and its end turns to the next photo. The bars choose a photo; a swipe on the photo does too.
(function () {
  var stage = document.querySelector('.vault-stage');
  if (!stage) return;
  var box = stage.querySelector('.vault-slides');
  var slides = stage.querySelectorAll('.vault-slide');
  var dots = stage.querySelectorAll('.vault-dot');
  var play = stage.querySelector('.vault-play');
  var amb = document.querySelectorAll('.vault-amb img');
  if (!box || slides.length < 2 || dots.length !== slides.length) return;
  var still = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var cur = 0, busy = false;

  function go(n) {
    n = (n + slides.length) % slides.length;
    if (n === cur || busy) return;
    var from = slides[cur], to = slides[n];
    dots[cur].removeAttribute('aria-current');
    dots[n].setAttribute('aria-current', 'true');
    if (amb[cur]) amb[cur].classList.remove('is-on');
    if (amb[n]) amb[n].classList.add('is-on');
    cur = n;
    box.classList.add('is-ready');
    if (still) { from.classList.remove('is-on'); to.classList.add('is-on'); return; }
    busy = true;
    function done(e) {
      if (e && e.target !== to) return;
      to.removeEventListener('animationend', done);
      clearTimeout(safety);
      to.classList.remove('is-in');
      from.classList.remove('is-on');
      box.classList.remove('is-wiping');
      busy = false;
    }
    var safety = setTimeout(done, 2000);
    to.addEventListener('animationend', done);
    to.classList.add('is-on', 'is-in');
    box.classList.add('is-ready', 'is-wiping');
  }

  Array.prototype.forEach.call(dots, function (dot, i) {
    dot.addEventListener('click', function () { go(i); });
  });
  var x0 = null;
  box.addEventListener('pointerdown', function (e) { x0 = e.clientX; });
  box.addEventListener('pointercancel', function () { x0 = null; });
  box.addEventListener('pointerup', function (e) {
    if (x0 === null) return;
    var dx = e.clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) go(cur + (dx < 0 ? 1 : -1));
  });

  if (!still) {
    stage.classList.add('is-auto');
    stage.addEventListener('animationend', function (e) {
      if (e.animationName === 'vault-fill' && !stage.closest('[hidden]')) go(cur + 1);
    });
    if (play) play.addEventListener('click', function () {
      var paused = stage.classList.toggle('is-paused');
      play.setAttribute('aria-label', play.getAttribute(paused ? 'data-play' : 'data-pause'));
      box.setAttribute('aria-live', paused ? 'polite' : 'off');
    });
  } else {
    box.setAttribute('aria-live', 'polite');
  }
  stage.querySelector('.vault-controls').hidden = false;
})();

(function () {
  var block = document.getElementById('vault');
  var form = document.getElementById('vault-form');
  if (!block || !form) return;
  var input = document.getElementById('vault-code');
  var msg = document.getElementById('vault-msg');
  var gate = document.getElementById('vault-gate');
  var target = document.getElementById('vault-content');
  var button = form.querySelector('button[type="submit"]');
  var KEY = 'ecoes-defense-code';

  function say(text) { msg.textContent = text; msg.hidden = !text; }
  function norm(code) { return String(code || '').replace(/[^0-9A-Za-z]/g, '').toUpperCase(); }
  function bytes(b64) {
    var bin = atob(b64), out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  var data;
  try { data = JSON.parse(block.textContent); } catch (e) { data = null; }
  if (!data || !data.ct || !window.crypto || !crypto.subtle || !window.TextEncoder) {
    say(form.getAttribute('data-nocrypto'));
    button.disabled = true;
    return;
  }

  function unlock(code) {
    return crypto.subtle.importKey('raw', new TextEncoder().encode(norm(code)), 'PBKDF2', false, ['deriveKey'])
      .then(function (base) {
        return crypto.subtle.deriveKey({ name: 'PBKDF2', salt: bytes(data.salt), iterations: data.iter, hash: 'SHA-256' },
          base, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
      })
      .then(function (key) {
        return crypto.subtle.decrypt({ name: 'AES-GCM', iv: bytes(data.iv) }, key, bytes(data.ct))
          .then(function (buf) { return { key: key, html: new TextDecoder().decode(buf) }; });
      });
  }

  function photos(key) {
    Array.prototype.forEach.call(target.querySelectorAll('img[data-vault-src]'), function (img) {
      var name = img.getAttribute('data-vault-src');
      fetch(name)
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); })
        .then(function (buf) {
          return crypto.subtle.decrypt({ name: 'AES-GCM', iv: new Uint8Array(buf, 0, 12), additionalData: new TextEncoder().encode(name) },
            key, new Uint8Array(buf, 12));
        })
        .then(function (plain) {
          img.src = URL.createObjectURL(new Blob([plain], { type: img.getAttribute('data-vault-type') || 'image/webp' }));
          img.removeAttribute('data-vault-src');
        })
        .catch(function () {});
    });
  }

  function open(opened, focus) {
    target.innerHTML = opened.html;
    target.hidden = false;
    gate.hidden = true;
    document.documentElement.classList.add('vault-open');
    photos(opened.key);
    if (focus) { window.scrollTo(0, 0); target.focus({ preventScroll: true }); }
  }

  var saved = null;
  try { saved = sessionStorage.getItem(KEY); } catch (e) {}
  if (saved) {
    unlock(saved).then(function (opened) { open(opened, false); }, function () {
      try { sessionStorage.removeItem(KEY); } catch (e) {}
    });
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var code = norm(input.value);
    if (!code) { say(form.getAttribute('data-empty')); input.focus(); return; }
    button.disabled = true;
    say(form.getAttribute('data-busy'));
    unlock(code).then(function (opened) {
      try { sessionStorage.setItem(KEY, code); } catch (err) {}
      say('');
      open(opened, true);
    }, function () {
      say(form.getAttribute('data-wrong'));
      input.select();
    }).then(function () { button.disabled = false; });
  });

  document.addEventListener('click', function (e) {
    var lock = e.target.closest && e.target.closest('[data-vault-lock]');
    if (!lock) return;
    try { sessionStorage.removeItem(KEY); } catch (err) {}
    window.location.reload();
  });
})();
