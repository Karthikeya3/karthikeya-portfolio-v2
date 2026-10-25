/* ══════════════════════════════════════════════════════════════
   Everything here is an enhancement. The page is complete and
   readable before this file runs, and nothing disappears if it
   never loads — picking a company and picking a job are both
   plain radio buttons, handled entirely in CSS.

     1. Remember the light/dark choice
     2. Reveal the résumé's Save as PDF button
     3. Scroll arrows for the company row, and keeping the
        chosen circle on screen
   ══════════════════════════════════════════════════════════════ */
(function () {
  "use strict";

  var root = document.documentElement;
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ── 1. Appearance ──────────────────────────────────────────
     Applied before paint by an inline script in <head>; this only
     wires the control. With nothing stored, the system setting
     decides, as it does across Apple's own apps. */
  var toggle = document.querySelector("[data-theme-toggle]");
  if (toggle) {
    var current = function () {
      return root.getAttribute("data-theme") ||
        (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    };
    var label = function () {
      toggle.setAttribute("aria-label",
        current() === "dark" ? "Switch to light appearance" : "Switch to dark appearance");
    };
    label();
    toggle.addEventListener("click", function () {
      var next = current() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
      label();
    });
  }

  /* ── 2. Save as PDF ─────────────────────────────────────────
     The résumé's button ships hidden and appears only once this
     file can make it work, so there is never a control that looks
     live and does nothing. Cmd-P works either way. */
  var printBtn = document.querySelector("[data-print]");
  if (printBtn) {
    printBtn.hidden = false;
    printBtn.addEventListener("click", function () { window.print(); });
  }

  /* ── 3. The company row ─────────────────────────────────────
     Selection is pure CSS. This adds the arrows, and only when
     the row actually overflows — there is no point offering to
     scroll something that already fits. */
  var row = document.querySelector(".collection__scroll");
  var navc = document.querySelector("[data-coll-nav]");

  if (row && navc) {
    var prev = navc.querySelector("[data-coll-prev]");
    var next = navc.querySelector("[data-coll-next]");

    var sync = function () {
      var over = row.scrollWidth - row.clientWidth > 4;
      navc.classList.toggle("is-on", over);
      if (!over) return;
      prev.disabled = row.scrollLeft < 8;
      next.disabled = row.scrollLeft > row.scrollWidth - row.clientWidth - 8;
    };
    var nudge = function (dir) {
      row.scrollBy({ left: dir * Math.max(200, row.clientWidth * 0.7),
                     behavior: reduce ? "auto" : "smooth" });
    };

    prev.addEventListener("click", function () { nudge(-1); });
    next.addEventListener("click", function () { nudge(1); });
    row.addEventListener("scroll", sync, { passive: true });
    addEventListener("resize", sync, { passive: true });
    sync();

    /* keep the chosen circle on screen when it's picked by keyboard */
    document.querySelectorAll('.picker > input[type="radio"]').forEach(function (r, i) {
      r.addEventListener("change", function () {
        var el = row.children[i];
        if (el && el.scrollIntoView) {
          el.scrollIntoView({ inline: "center", block: "nearest",
                              behavior: reduce ? "auto" : "smooth" });
        }
      });
    });
  }

  /* ── 4. The job chips ───────────────────────────────────────
     On a phone the chips are a sideways scroller, so the one you
     pick has to come to you. On a wider screen they wrap and
     nothing needs moving, so this does nothing there. */
  document.querySelectorAll(".jobs").forEach(function (group) {
    var chips = group.querySelector(".jobchips");
    if (!chips) return;
    group.querySelectorAll('input[type="radio"]').forEach(function (r, i) {
      r.addEventListener("change", function () {
        if (chips.scrollWidth - chips.clientWidth < 4) return;
        var el = chips.children[i];
        if (el && el.scrollIntoView) {
          el.scrollIntoView({ inline: "center", block: "nearest",
                              behavior: reduce ? "auto" : "smooth" });
        }
      });
    });
  });
})();
