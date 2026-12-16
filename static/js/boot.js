// Optional enhancement: a fake terminal boot, played once per browser session.
// The inline <head> script decides whether to boot (first page of the session or ?boot,
// never with prefers-reduced-motion) and covers the page with html.boot-pending.
//
// Browsers only allow sound after the visitor interacts, so the boot waits on a
// "power on" screen. The key press or click that powers on also unlocks the audio,
// which is synthesised with the Web Audio API (no sound files). Esc skips straight to
// the site, and any key, click, tap or scroll skips the boot once it is running.
// The overlay is aria-hidden, so screen readers go straight to the real content.
(function () {
  var root = document.documentElement;
  if (!root.classList.contains("boot-pending")) return;

  var tpl = document.getElementById("boot-log");
  if (!tpl || !tpl.content) { root.classList.remove("boot-pending"); return; }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  var screen = el("div", "boot-screen");
  screen.setAttribute("aria-hidden", "true");
  var gate = el("div", "boot-gate");
  var gateMain = el("p", "boot-gate-main", "press any key or click to power on");
  gateMain.appendChild(el("span", "cursor"));
  gate.appendChild(gateMain);
  gate.appendChild(el("p", "boot-gate-sub", "sound on · esc to skip"));
  var log = el("div", "boot-log");
  var hint = el("p", "boot-hint", "press any key to skip");
  screen.appendChild(gate);
  screen.appendChild(log);
  screen.appendChild(hint);
  document.body.appendChild(screen);
  root.classList.remove("boot-pending");

  // ---------- sound ----------
  var ctx = null;
  var master = null;
  var noise = null;

  function initAudio() {
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      ctx = new AC();
      if (ctx.state === "suspended") ctx.resume();
      master = ctx.createGain();
      master.gain.value = 0.5;
      master.connect(ctx.destination);
      noise = ctx.createBuffer(1, Math.floor(ctx.sampleRate * 0.25), ctx.sampleRate);
      var data = noise.getChannelData(0);
      for (var i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    } catch (e) { ctx = null; }
  }

  function envelope(vol, attack, decay) {
    var g = ctx.createGain();
    var t = ctx.currentTime;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t + attack + decay);
    g.connect(master);
    return g;
  }

  function tone(freq, type, vol, attack, decay) {
    if (!ctx) return;
    var o = ctx.createOscillator();
    o.type = type;
    o.frequency.value = freq;
    o.connect(envelope(vol, attack, decay));
    o.start();
    o.stop(ctx.currentTime + attack + decay + 0.05);
  }

  function burst(freq, q, vol, decay) {
    if (!ctx) return;
    var src = ctx.createBufferSource();
    src.buffer = noise;
    var f = ctx.createBiquadFilter();
    f.type = "bandpass";
    f.frequency.value = freq;
    f.Q.value = q;
    src.connect(f);
    f.connect(envelope(vol, 0.002, decay));
    src.start(0, Math.random() * 0.2);
    src.stop(ctx.currentTime + decay + 0.05);
  }

  var sound = {
    powerOn: function () { tone(55, "sine", 0.9, 0.01, 0.45); burst(300, 0.7, 0.5, 0.3); },
    tick: function () { burst(2600 + Math.random() * 1400, 3, 0.16, 0.025); },
    key: function () { burst(1500 + Math.random() * 900, 2, 0.55, 0.05); tone(160 + Math.random() * 40, "triangle", 0.15, 0.002, 0.04); },
    enter: function () { burst(900, 1.5, 0.7, 0.09); tone(110, "triangle", 0.25, 0.002, 0.08); },
    beep: function () { tone(1000, "square", 0.07, 0.005, 0.18); }
  };

  // ---------- typing ----------
  var lines = tpl.content.children;
  var lineIndex = 0;
  var timer = null;
  var finished = false;
  var lastTick = 0;
  var skipEvents = ["keydown", "pointerdown", "wheel", "touchstart"];

  function wait(fn, ms) { timer = setTimeout(fn, ms); }

  // Reveal one line character by character. Text inside .b-typed is "typed by hand".
  function typeLine(line, done) {
    var nodes = [];
    var walker = document.createTreeWalker(line, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      var n = walker.currentNode;
      nodes.push({ node: n, text: n.nodeValue, human: !!(n.parentNode.closest && n.parentNode.closest(".b-typed")) });
      n.nodeValue = "";
    }
    log.appendChild(line);
    var ni = 0;
    var ci = 0;
    function step() {
      if (finished) return;
      while (ni < nodes.length && ci >= nodes[ni].text.length) { ni += 1; ci = 0; }
      if (ni >= nodes.length) { done(); return; }
      var item = nodes[ni];
      if (item.human) {
        ci += 1;
        item.node.nodeValue = item.text.slice(0, ci);
        sound.key();
        wait(step, 110 + Math.random() * 120);
        return;
      }
      // A few characters per frame.
      ci = Math.min(item.text.length, ci + 3);
      item.node.nodeValue = item.text.slice(0, ci);
      var now = Date.now();
      if (now - lastTick > 34) { sound.tick(); lastTick = now; }
      wait(step, 16);
    }
    step();
  }

  function nextLine() {
    if (finished) return;
    if (lineIndex >= lines.length) {
      sound.enter();
      wait(finish, 500);
      return;
    }
    var line = lines[lineIndex].cloneNode(true);
    lineIndex += 1;
    var isLogin = !!line.querySelector(".b-typed");
    // "[  OK  ]" service lines print whole, like a real boot log, with one click each.
    if (/^\s*\[/.test(line.textContent)) {
      log.appendChild(line);
      sound.tick();
      wait(nextLine, 45 + Math.random() * 60);
      return;
    }
    var start = function () {
      typeLine(line, function () {
        if (/Memory test/.test(line.textContent)) sound.beep();
        wait(nextLine, lineIndex < 4 ? 220 : 70 + Math.random() * 90);
      });
    };
    if (isLogin) wait(start, 350); else start();
  }

  function finish() {
    if (finished) return;
    finished = true;
    clearTimeout(timer);
    skipEvents.forEach(function (e) { window.removeEventListener(e, finish, true); });
    gateEvents.forEach(function (e) { window.removeEventListener(e, onGate, true); });
    screen.classList.add("boot-out");
    setTimeout(function () {
      screen.remove();
      if (ctx && ctx.close) ctx.close();
    }, 420);
  }

  // ---------- power-on gate ----------
  var gateEvents = ["keydown", "pointerup"];

  function onGate(e) {
    gateEvents.forEach(function (ev) { window.removeEventListener(ev, onGate, true); });
    if (e.type === "keydown" && e.key === "Escape") { finish(); return; }
    initAudio();
    sound.powerOn();
    screen.classList.add("boot-on");
    // Listen for skips only after this gesture, so the power-on key doesn't also skip.
    setTimeout(function () {
      skipEvents.forEach(function (ev) { window.addEventListener(ev, finish, { capture: true, passive: true }); });
    }, 300);
    wait(nextLine, 350);
  }

  gateEvents.forEach(function (e) { window.addEventListener(e, onGate, { capture: true, passive: true }); });
})();
