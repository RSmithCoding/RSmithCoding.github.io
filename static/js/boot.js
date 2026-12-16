// Optional enhancement: a fake terminal boot log, played once per browser session.
// The inline <head> script decides whether to boot (first page of the session or ?boot,
// never with prefers-reduced-motion) and covers the page with html.boot-pending.
// Any key, click, tap or scroll skips it. The overlay is aria-hidden, so screen
// readers go straight to the real content underneath.
(function () {
  var root = document.documentElement;
  if (!root.classList.contains("boot-pending")) return;

  var tpl = document.getElementById("boot-log");
  if (!tpl || !tpl.content) { root.classList.remove("boot-pending"); return; }

  var screen = document.createElement("div");
  screen.className = "boot-screen";
  screen.setAttribute("aria-hidden", "true");
  var log = document.createElement("div");
  log.className = "boot-log";
  var hint = document.createElement("p");
  hint.className = "boot-hint";
  hint.textContent = "press any key to skip";
  screen.appendChild(log);
  screen.appendChild(hint);
  document.body.appendChild(screen);
  root.classList.remove("boot-pending");

  var lines = tpl.content.children;
  var i = 0;
  var timer;
  var finished = false;
  var events = ["keydown", "pointerdown", "wheel", "touchstart"];

  function next() {
    if (i >= lines.length) { timer = setTimeout(finish, 650); return; }
    log.appendChild(lines[i].cloneNode(true));
    i += 1;
    // BIOS lines are slow, service lines rattle past.
    timer = setTimeout(next, i < 4 ? 260 : 60 + Math.random() * 110);
  }

  function finish() {
    if (finished) return;
    finished = true;
    clearTimeout(timer);
    events.forEach(function (e) { window.removeEventListener(e, finish, true); });
    screen.classList.add("boot-out");
    setTimeout(function () { screen.remove(); }, 420);
  }

  events.forEach(function (e) { window.addEventListener(e, finish, { capture: true, passive: true }); });
  next();
})();
