// sitebar: opens and closes the site bar's menus (click, Enter/Space, arrow keys, Escape, a click outside),
// opens the phone menu, and marks the section in view in the "On this page" row. The markup is sitebar.py's.
(function () {
  "use strict";
  var bar = document.querySelector(".sitebar");
  if (!bar) return;
  var phone = window.matchMedia("(max-width: 899px)");
  var toggle = bar.querySelector(".sitebar__toggle");
  var groups = Array.prototype.slice.call(bar.querySelectorAll(".sitebar__group > button"));

  function items(btn) { return Array.prototype.slice.call(btn.nextElementSibling.querySelectorAll("a")); }
  function setGroup(btn, open) { btn.setAttribute("aria-expanded", open ? "true" : "false"); }
  function closeGroups(except) { groups.forEach(function (b) { if (b !== except) setGroup(b, false); }); }
  function setPhone(open) {
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) { bar.setAttribute("data-open", ""); groups.forEach(function (b) { setGroup(b, true); }); }
    else { bar.removeAttribute("data-open"); closeGroups(null); }
  }

  groups.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") !== "true";
      if (!phone.matches) closeGroups(btn);
      setGroup(btn, open);
    });
    btn.addEventListener("keydown", function (e) {
      if (phone.matches || (e.key !== "ArrowDown" && e.key !== "ArrowUp")) return;
      e.preventDefault();
      closeGroups(btn); setGroup(btn, true);
      var list = items(btn); (e.key === "ArrowDown" ? list[0] : list[list.length - 1]).focus();
    });
    btn.nextElementSibling.addEventListener("keydown", function (e) {
      if (phone.matches) return;
      var list = items(btn), i = list.indexOf(document.activeElement);
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        list[(i + (e.key === "ArrowDown" ? 1 : list.length - 1)) % list.length].focus();
      } else if (e.key === "Home" || e.key === "End") {
        e.preventDefault(); list[e.key === "Home" ? 0 : list.length - 1].focus();
      }
    });
  });

  toggle.addEventListener("click", function () { setPhone(toggle.getAttribute("aria-expanded") !== "true"); });

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var open = groups.filter(function (b) { return b.getAttribute("aria-expanded") === "true"; })[0];
    if (phone.matches && bar.hasAttribute("data-open")) { setPhone(false); toggle.focus(); }
    else if (open) { setGroup(open, false); open.focus(); }
  });
  document.addEventListener("click", function (e) {
    if (bar.contains(e.target)) return;
    if (phone.matches) setPhone(false); else closeGroups(null);
  });
  bar.addEventListener("focusout", function (e) {
    if (phone.matches || (e.relatedTarget && bar.contains(e.relatedTarget))) return;
    closeGroups(null);
  });
  phone.addEventListener("change", function () { setPhone(false); });

  // "On this page": every section on one line when they all fit, else one button that opens them as a menu;
  // the section in view gets aria-current="location" and its name shows on the button
  var page = bar.querySelector(".sitebar__page");
  if (!page) return;
  var row = page.querySelector(".sitebar__pagelinks"), btn = page.querySelector(".sitebar__pagebtn");
  var cur = page.querySelector(".sitebar__pagecur");
  function setRow(open) { btn.setAttribute("aria-expanded", open ? "true" : "false"); }
  function fit() {
    page.removeAttribute("data-compact");
    if (phone.matches) return;
    var box = page.querySelector(".sitebar__pagein").getBoundingClientRect();
    var pad = parseFloat(getComputedStyle(page.querySelector(".sitebar__pagein")).paddingRight) || 0;
    var last = row.lastElementChild && row.lastElementChild.getBoundingClientRect();
    if (row.scrollWidth > row.clientWidth + 1 || (last && last.right > box.right - pad + 0.5)) page.setAttribute("data-compact", "");
  }
  btn.addEventListener("click", function () { setRow(btn.getAttribute("aria-expanded") !== "true"); });
  row.addEventListener("click", function (e) { if (e.target.closest("a")) setRow(false); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && btn.getAttribute("aria-expanded") === "true") { setRow(false); btn.focus(); }
  });
  document.addEventListener("click", function (e) { if (!page.contains(e.target)) setRow(false); });
  window.addEventListener("resize", function () { setRow(false); fit(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  fit();

  var pairs = Array.prototype.slice.call(row.querySelectorAll('a[href^="#"]')).map(function (a) {
    return { a: a, el: document.getElementById(decodeURIComponent(a.hash.slice(1))) };
  }).filter(function (p) { return p.el; });
  if (!pairs.length) return;
  var current = null, queued = false;

  function pick() {
    var top = bar.getBoundingClientRect().bottom;
    var line = top + Math.min(160, (window.innerHeight - top) * 0.3);
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) return pairs[pairs.length - 1];
    var hit = null;
    for (var i = 0; i < pairs.length; i++) if (pairs[i].el.getBoundingClientRect().top <= line) hit = pairs[i];
    return hit;
  }
  function update() {
    queued = false;
    var p = pick();
    if (p === current) return;
    if (current) current.a.removeAttribute("aria-current");
    current = p;
    if (p) p.a.setAttribute("aria-current", "location");
    cur.textContent = p ? p.a.textContent : "";
  }
  function queue() { if (!queued) { queued = true; window.requestAnimationFrame(update); } }
  window.addEventListener("scroll", queue, { passive: true });
  window.addEventListener("resize", queue);
  window.addEventListener("hashchange", queue);
  update();
})();
