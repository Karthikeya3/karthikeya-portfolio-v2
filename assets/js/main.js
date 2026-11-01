/* ══════════════════════════════════════════════════════════════
   Everything here is an enhancement. The page is complete and
   readable before this file runs, and nothing disappears if it
   never loads — picking a company and picking a job are both
   plain radio buttons, handled entirely in CSS.

     1. Remember the light/dark choice
     2. Reveal the résumé's Save as PDF button
     3. Scroll arrows for the company row, and keeping the
        chosen circle on screen
     4. Keep the selected job chip on screen
     5. Reveal the journey and show its scroll progress
     6. Explore the brands and open individual Work-page links
     7. Count the role ring's headline figure up when the ball lands
   ══════════════════════════════════════════════════════════════ */
(function () {
  "use strict";

  var root = document.documentElement;
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Motion never hides content before JavaScript, blocks scrolling or
     changes reading order. Replaying a panel cancels its previous entrance. */
  var motionPreference = matchMedia("(prefers-reduced-motion: reduce)");
  var arrive = function (element, delay, distance, duration, dx) {
    if (reduce || !element || !element.animate) return;
    element.getAnimations().forEach(function (animation) { animation.cancel(); });
    var from = "translate(" + (dx || 0) + "px," + (distance || 28) + "px) scale(.99)";
    element.animate([
      { opacity: 0, transform: from },
      { opacity: 1, transform: "translate(0,0) scale(1)" }
    ], { duration: duration || 560, delay: delay || 0,
      easing: getComputedStyle(root).getPropertyValue("--motion-enter").trim() || "cubic-bezier(.2,.82,.2,1)",
      fill: "backwards" });
  };
  motionPreference.addEventListener("change", function (event) {
    reduce = event.matches;
    if (reduce) document.getAnimations().forEach(function (animation) { animation.finish(); });
  });

  if (!reduce && "IntersectionObserver" in window) {
    var entranceObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        arrive(entry.target, 0, 32);
        entranceObserver.unobserve(entry.target);
      });
    }, { threshold: 0.08, rootMargin: "0px 0px -30px 0px" });
    document.querySelectorAll(".section-top, .agency-intro, .agency-closing, .case-cover, .role-case").forEach(function (element) {
      entranceObserver.observe(element);
    });
    document.querySelectorAll(".hero .headline-xl, .hero .intro, .hero .portrait-frame, .work-view-switch").forEach(function (element, index) {
      arrive(element, index * 90, 24);
    });
  }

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

  /* ── 5. Journey ────────────────────────────────────────────
     The story stays readable without JavaScript. These classes
     add the entrance animation; reduced motion reveals every
     milestone immediately and uses a completed progress line. */
  document.querySelectorAll("[data-journey]").forEach(function (journey) {
    var steps = Array.prototype.slice.call(journey.querySelectorAll("[data-journey-step]"));
    if (!steps.length) return;

    var revealAll = function () {
      steps.forEach(function (step) { step.classList.add("is-seen"); });
    };
    if (reduce) {
      revealAll();
      journey.style.setProperty("--journey-progress", "1");
      return;
    }

    if ("IntersectionObserver" in window) {
      var observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("is-seen");
          /* On the zig-zag layout each step arrives from the side it sits on,
             so the eye travels along the snake instead of straight down. */
          var wide = matchMedia("(min-width: 900px)").matches;
          var dx = wide ? (entry.target.dataset.side === "left" ? -34 : 34) : 0;
          arrive(entry.target.querySelector(".journey-date"), 0, 14, 520, dx * 0.5);
          arrive(entry.target.querySelector(".journey-body"), 90, 22, 640, dx);
          observer.unobserve(entry.target);
        });
      }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });
      steps.forEach(function (step) { observer.observe(step); });
    } else {
      revealAll();
    }

    var queued = false;
    var syncProgress = function () {
      queued = false;
      var first = steps[0].getBoundingClientRect();
      var last = steps[steps.length - 1].getBoundingClientRect();
      var anchor = window.innerHeight * 0.75;
      var distance = Math.max(1, last.top - first.top);
      var progress = Math.max(0, Math.min(1, (anchor - first.top) / distance));
      journey.style.setProperty("--journey-progress", progress.toFixed(4));
    };
    var queueProgress = function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(syncProgress);
    };
    addEventListener("scroll", queueProgress, { passive: true });
    addEventListener("resize", queueProgress, { passive: true });
    syncProgress();
  });

  /* ── 6. Brand explorer ─────────────────────────────────────
     All brand panels are in the document for a readable fallback.
     Buttons only appear once this script can select their panels.
     Native buttons retain their familiar keyboard behaviour. */
  document.querySelectorAll("[data-brand-explorer]").forEach(function (explorer) {
    var options = explorer.querySelector("[data-brand-options]");
    var panels = Array.prototype.slice.call(explorer.querySelectorAll("[data-brand-panel]"));
    var buttons = Array.prototype.slice.call(explorer.querySelectorAll("[data-brand-target]"));
    if (!options || !panels.length || !buttons.length) return;

    var getPanel = function (button) {
      var id = button.getAttribute("data-brand-target") || button.getAttribute("aria-controls");
      if (!id) return null;
      id = id.replace(/^#/, "");
      return panels.filter(function (panel) { return panel.id === id; })[0] || null;
    };
    var select = function (button) {
      var selected = getPanel(button);
      if (!selected) return;
      var changed = !selected.classList.contains("is-active");
      if (explorer.classList.contains("contribution-explorer")) selected.parentElement.scrollTop = 0;
      buttons.forEach(function (item) {
        var active = item === button;
        item.setAttribute("aria-pressed", active ? "true" : "false");
        item.classList.toggle("is-active", active);
      });
      panels.forEach(function (panel) {
        var active = panel === selected;
        panel.hidden = !active;
        panel.classList.toggle("is-active", active);
      });
      if (changed && selected.getClientRects().length) {
        arrive(selected, 0, 16, 460);
        selected.querySelectorAll(".agency-nodes li").forEach(function (node, index) {
          arrive(node, 90 + index * 105, 14, 420);
        });
      }
    };
    var first = buttons.filter(function (button) {
      return button.getAttribute("aria-pressed") === "true" && getPanel(button);
    })[0] || buttons.filter(function (button) { return getPanel(button); })[0];
    if (!first) return;
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        select(button);
        if ((explorer.classList.contains("contribution-explorer") || explorer.classList.contains("role-explorer")) && matchMedia("(max-width: 734px)").matches) {
          var panel = getPanel(button);
          panel.focus({ preventScroll: true });
          panel.scrollIntoView({ block: "start", behavior: reduce ? "auto" : "smooth" });
        }
      });
    });
    select(first);
    options.hidden = false;
  });

  /* Work can be explored by company or by responsibility. */
  var workModes = document.querySelectorAll("[data-work-mode]");
  var workViews = document.querySelectorAll("[data-work-view]");
  var setWorkMode = function (mode) {
    if (!workModes.length) return;
    workModes.forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.getAttribute("data-work-mode") === mode));
    });
    workViews.forEach(function (view) {
      var wasHidden = view.hidden;
      view.hidden = view.getAttribute("data-work-view") !== mode;
      if (wasHidden && !view.hidden) arrive(view, 0, 16, 460);
    });
    if (mode === "company" && typeof sync === "function") requestAnimationFrame(sync);
  };
  if (workModes.length) {
    workModes.forEach(function (button) {
      button.addEventListener("click", function () { setWorkMode(button.getAttribute("data-work-mode")); });
    });
    document.querySelector(".work-view-switch").hidden = false;
    setWorkMode("company");
    document.querySelectorAll("[data-company-target]").forEach(function (button) {
      button.hidden = false;
      button.addEventListener("click", function () {
        var radio = document.getElementById("eng" + button.getAttribute("data-company-target"));
        if (!radio) return;
        setWorkMode("company");
        radio.checked = true;
        radio.dispatchEvent(new Event("change", { bubbles: true }));
        var entries = document.querySelectorAll(".picker .entry");
        var entry = entries[Number(button.getAttribute("data-company-target"))];
        requestAnimationFrame(function () {
          if (entry) { entry.setAttribute("tabindex", "-1"); entry.focus({preventScroll:true}); entry.scrollIntoView({block:"start",behavior:reduce?"auto":"smooth"}); }
        });
      });
    });
    var openRoleHash = function () {
      if (location.hash.indexOf("#role-") !== 0) return;
      var aliases = {
        "product-management":"product-projects", "project-management":"product-projects",
        "ecommerce":"product-projects", "user-experience":"product-projects",
        "performance-marketing":"growth-marketing", "marketing":"growth-marketing", "creative-direction":"growth-marketing",
        "business-development":"business-clients", "account-management":"business-clients",
        "strategy":"strategy-commercial", "pricing":"strategy-commercial",
        "hiring":"people-hiring", "delivery-systems":"systems-operations"
      };
      var requested = location.hash.slice(6);
      var destination = "#role-" + (aliases[requested] || requested);
      var match = Array.prototype.filter.call(document.querySelectorAll(".role-choice"), function (button) {
        return "#" + button.getAttribute("data-brand-target") === destination;
      })[0];
      if (match) { setWorkMode("roles"); match.click(); }
    };
    addEventListener("hashchange", openRoleHash);
    openRoleHash();
  }

  /* Brand links can point to a chip inside a CSS-selected Work
     entry. Select its company first so the destination exists in
     the layout, then let the browser bring that chip into view. */
  var openBrandHash = function () {
    if (location.hash.indexOf("#brand-") !== 0) return;
    var id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (e) { return; }
    var target = document.getElementById(id);
    if (!target) return;
    var entry = target.closest(".entry");
    var picker = target.closest(".picker");
    if (!entry || !picker) return;
    setWorkMode("company");
    var entries = picker.querySelector(".entries");
    if (!entries) return;
    var entryList = Array.prototype.filter.call(entries.children, function (item) {
      return item.classList.contains("entry");
    });
    var index = entryList.indexOf(entry);
    var radios = Array.prototype.filter.call(picker.children, function (item) {
      return item.matches('input[type="radio"]');
    });
    var radio = radios[index];
    if (!radio) return;
    radio.checked = true;
    radio.dispatchEvent(new Event("change", { bubbles: true }));
    requestAnimationFrame(function () {
      if (target.scrollIntoView) {
        target.scrollIntoView({ block: "center", inline: "nearest",
                                behavior: reduce ? "auto" : "smooth" });
      }
    });
  };
  addEventListener("hashchange", openBrandHash);
  openBrandHash();

  /* ── 7. The interactive role ring & counter ──────────────────
     Turns the 10-role visual into a smooth, interactive orbit wheel.
     Visitors can click any node or indicator, step with arrows or
     keys, pause/resume, and hover to pause. Arms, spokes, and
     numbers transition with fluid spring physics. */
  (function initRoleRing() {
    var ringFigure = document.querySelector("[data-ring-figure]") || document.querySelector(".ring-figure");
    if (!ringFigure) return;

    var arm = ringFigure.querySelector(".ring__arm");
    var ball = ringFigure.querySelector(".ring__ball");
    var progress = ringFigure.querySelector(".ring__progress");
    var nodes = ringFigure.querySelectorAll(".ring__node");
    var spokes = ringFigure.querySelectorAll(".ring__spoke");
    var proofItems = ringFigure.querySelectorAll(".ring__proof > li");
    var dotBtns = ringFigure.querySelectorAll(".ring__dot-btn");
    var prevBtn = ringFigure.querySelector(".ring__nav-btn--prev");
    var nextBtn = ringFigure.querySelector(".ring__nav-btn--next");
    var playPauseBtn = ringFigure.querySelector(".ring__playpause");
    var playIcon = ringFigure.querySelector(".ring__play-icon");
    var pauseIcon = ringFigure.querySelector(".ring__pause-icon");

    var total = proofItems.length || 10;
    var circumference = 263.89; // 2 * π * 42
    var stepAngle = 360 / total; // 36deg

    var currentIndex = 0;
    var accumulatedRotation = 0;
    var isPlaying = !reduce;
    var timer = null;
    var isHovered = false;

    // Number ticker logic for figures
    var tickerFrames = {};
    function animateCounter(itemIndex) {
      if (reduce) return;
      var item = proofItems[itemIndex];
      if (!item) return;
      var figure = item.querySelector(".ring__value b");
      if (!figure) return;
      var final = figure.getAttribute("data-original-val") || figure.textContent.trim();
      if (!figure.getAttribute("data-original-val")) {
        figure.setAttribute("data-original-val", final);
      }
      var parts = final.match(/^([^\d]*)(\d+(?:\.\d+)?)(.*)$/);
      if (!parts) return;
      var prefix = parts[1], target = parseFloat(parts[2]), suffix = parts[3];
      var decimals = (parts[2].split(".")[1] || "").length;

      if (tickerFrames[itemIndex]) cancelAnimationFrame(tickerFrames[itemIndex]);
      var started = performance.now();
      var duration = 950;
      var step = function (now) {
        var elapsed = now - started;
        var t = Math.min(1, elapsed / duration);
        var eased = 1 - Math.pow(1 - t, 3);
        figure.textContent = t < 1 ? prefix + (target * eased).toFixed(decimals) + suffix : final;
        if (t < 1) {
          tickerFrames[itemIndex] = requestAnimationFrame(step);
        } else {
          figure.textContent = final;
        }
      };
      tickerFrames[itemIndex] = requestAnimationFrame(step);
    }

    function setRole(targetIndex, direction) {
      targetIndex = (targetIndex % total + total) % total;

      // Calculate continuous forward or backward rotation
      var diff = targetIndex - currentIndex;
      if (direction === "next") {
        if (diff <= 0) diff += total;
      } else if (direction === "prev") {
        if (diff >= 0) diff -= total;
      } else {
        // Direct click: take shortest circular distance
        if (diff > total / 2) diff -= total;
        if (diff < -total / 2) diff += total;
      }

      accumulatedRotation += diff * stepAngle;
      currentIndex = targetIndex;

      // Update arm rotation
      if (arm) {
        arm.style.transform = "rotate(" + accumulatedRotation + "deg)";
      }

      // Update progress track
      if (progress) {
        var offset = circumference * (1 - (currentIndex + 1) / total);
        progress.style.strokeDashoffset = offset.toFixed(2);
      }

      // Pulse ball on landing
      if (ball) {
        ball.classList.add("is-landing");
        setTimeout(function () {
          ball.classList.remove("is-landing");
        }, 380);
      }

      // Update active states on nodes, spokes, proof items, indicator buttons
      Array.prototype.forEach.call(nodes, function (node, idx) {
        var active = idx === currentIndex;
        node.classList.toggle("is-active", active);
        node.setAttribute("aria-selected", String(active));
      });

      Array.prototype.forEach.call(spokes, function (spoke, idx) {
        spoke.classList.toggle("is-active", idx === currentIndex);
      });

      Array.prototype.forEach.call(proofItems, function (item, idx) {
        var active = idx === currentIndex;
        item.classList.toggle("is-active", active);
      });

      Array.prototype.forEach.call(dotBtns, function (btn, idx) {
        btn.classList.toggle("is-active", idx === currentIndex);
      });

      // Animate digits of the newly active proof
      animateCounter(currentIndex);
    }

    function restartTimer() {
      clearTimeout(timer);
      if (!isPlaying || isHovered || reduce) return;
      timer = setTimeout(function () {
        setRole(currentIndex + 1, "next");
        restartTimer();
      }, 4500);
    }

    function updatePlayPauseUI() {
      if (playIcon) playIcon.hidden = isPlaying;
      if (pauseIcon) pauseIcon.hidden = !isPlaying;
      if (playPauseBtn) {
        playPauseBtn.setAttribute("aria-label", isPlaying ? "Pause animation" : "Play animation");
      }
    }

    // Node click handlers (the dots on the circular dial)
    Array.prototype.forEach.call(nodes, function (node) {
      var idx = parseInt(node.getAttribute("data-index"), 10);
      node.addEventListener("click", function () {
        setRole(idx);
        restartTimer();
      });
      node.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          setRole(idx);
          restartTimer();
        }
      });
    });

    // Indicator dot buttons under the proof card
    Array.prototype.forEach.call(dotBtns, function (btn) {
      var idx = parseInt(btn.getAttribute("data-index"), 10);
      btn.addEventListener("click", function () {
        setRole(idx);
        restartTimer();
      });
    });

    // Prev / Next buttons
    if (prevBtn) {
      prevBtn.addEventListener("click", function () {
        setRole(currentIndex - 1, "prev");
        restartTimer();
      });
    }

    if (nextBtn) {
      nextBtn.addEventListener("click", function () {
        setRole(currentIndex + 1, "next");
        restartTimer();
      });
    }

    // Play / Pause toggle button
    if (playPauseBtn) {
      playPauseBtn.addEventListener("click", function () {
        isPlaying = !isPlaying;
        updatePlayPauseUI();
        if (isPlaying) {
          restartTimer();
        } else {
          clearTimeout(timer);
        }
      });
    }

    // Pause on hover, resume on leave
    ringFigure.addEventListener("mouseenter", function () {
      isHovered = true;
      clearTimeout(timer);
    });

    ringFigure.addEventListener("mouseleave", function () {
      isHovered = false;
      if (isPlaying) restartTimer();
    });

    // Keyboard navigation when focused inside ring figure
    ringFigure.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") {
        e.preventDefault();
        setRole(currentIndex - 1, "prev");
        restartTimer();
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        setRole(currentIndex + 1, "next");
        restartTimer();
      }
    });

    // Mobile touch swipe support
    var touchStartX = 0;
    var touchStartY = 0;
    ringFigure.addEventListener("touchstart", function (e) {
      if (e.touches && e.touches[0]) {
        touchStartX = e.touches[0].clientX;
        touchStartY = e.touches[0].clientY;
      }
    }, { passive: true });

    ringFigure.addEventListener("touchend", function (e) {
      if (e.changedTouches && e.changedTouches[0]) {
        var dx = e.changedTouches[0].clientX - touchStartX;
        var dy = e.changedTouches[0].clientY - touchStartY;
        if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) {
          if (dx > 0) {
            setRole(currentIndex - 1, "prev");
          } else {
            setRole(currentIndex + 1, "next");
          }
          restartTimer();
        }
      }
    }, { passive: true });

    // Enable interactive mode and start
    ringFigure.classList.add("ring--interactive");
    setRole(0);
    updatePlayPauseUI();
    if (!reduce) restartTimer();
  })();
})();
