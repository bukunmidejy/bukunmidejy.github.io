/* Zenvoy website: motion and the booking form. No libraries. */
(function () {
  "use strict";
  var doc = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function store(k, v) { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (e) { return null; } }

  /* ---- arrival curtain: full on the first page, quick after that ---- */
  if (reduce) doc.classList.add("no-curtain");
  if (store("zv-seen")) doc.classList.add("quick");
  store("zv-seen", "1");
  function arrive() { setTimeout(function () { doc.classList.add("ready"); }, doc.classList.contains("quick") ? 60 : 900); }
  if (document.readyState === "complete") arrive(); else window.addEventListener("load", arrive);
  window.addEventListener("pageshow", function (e) { if (e.persisted) { doc.classList.remove("leaving"); doc.classList.add("ready"); } });

  /* ---- leaving: curtain drops, then the next page loads ---- */
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a");
    if (!a || reduce || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    if (a.target === "_blank" || a.hasAttribute("download")) return;
    var url = new URL(a.href, location.href);
    if (url.origin !== location.origin || !/^https?:/.test(url.protocol)) return;
    if (url.pathname === location.pathname && url.search === location.search) return; /* same page, maybe a #link */
    e.preventDefault();
    doc.classList.add("quick", "leaving");
    setTimeout(function () { location.href = a.href; }, 480);
  });

  /* ---- menu ---- */
  var menuBtn = $(".menu-btn"), nav = $("#nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
  var yr = $("[data-year]"); if (yr) yr.textContent = new Date().getFullYear();

  /* ---- reveal on scroll ---- */
  var auto = [".section-head", ".car-list .car", ".rail .car", ".uses li", ".steps li", ".chips li", ".notice", ".qa", ".contact-card",
              ".book-intro", ".form", ".band-row > *", ".corp-media", ".footer-grid > div", ".page-hero .lead", ".tabs", ".how-intro"];
  auto.forEach(function (sel) {
    $$(sel).forEach(function (el, i) {
      if (!el.hasAttribute("data-reveal")) el.setAttribute("data-reveal", "");
      if (!el.style.getPropertyValue("--rd")) el.style.setProperty("--rd", Math.min(i % 6, 5) * 0.08 + "s");
    });
  });
  var revealEls = $$("[data-reveal]");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else revealEls.forEach(function (el) { el.classList.add("in"); });

  /* ---- scroll-driven bits: progress, header, parallax, road, steps ---- */
  var header = $(".site-header"), progress = $(".progress");
  var parallax = $$("[data-parallax]");
  var steps = $(".steps--road");
  var lastY = window.scrollY, ticking = false;
  function onScroll() {
    var y = window.scrollY, h = document.documentElement.scrollHeight - innerHeight;
    if (progress) progress.style.setProperty("--p", h > 0 ? (y / h).toFixed(4) : 0);
    if (header) {
      header.classList.toggle("is-scrolled", y > 10);
      var hide = y > 160 && y > lastY && !(nav && nav.classList.contains("open"));
      header.classList.toggle("is-hidden", hide);
    }
    lastY = y;
    if (!reduce) {
      parallax.forEach(function (el) { el.style.translate = "0 " + (y * parseFloat(el.getAttribute("data-parallax"))).toFixed(1) + "px"; });
      if (car) car.scrollTo(y);
    }
    if (steps) {
      var r = steps.getBoundingClientRect(), mid = innerHeight * 0.6;
      var f = Math.max(0, Math.min(1, (mid - r.top) / r.height));
      steps.style.setProperty("--fill", f.toFixed(3));
      $$("li", steps).forEach(function (li) { li.classList.toggle("lit", li.getBoundingClientRect().top < mid); });
    }
    ticking = false;
  }
  window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });

  /* ---- the rolling car: drives in, then cruises while the road and city slide past ---- */
  var car = (function () {
    var el = $(".roll"), stage = $(".stage"); if (!el || !stage) return null;
    var wheels = $$(".roll-wheel", el), body = $(".roll-body", el);
    var R = 42, SRC_W = 760;                      /* wheel radius and width in the original photo */
    var carX = 0, target = 0, dist = 0, v = 0, cruise = 0, boost = 0, last = 0, running = false, visible = true, arrived = false;
    function geo() { var sw = stage.clientWidth, cw = el.getBoundingClientRect().width; return { sw: sw, cw: cw }; }
    function restX() { var g = geo(); return innerWidth < 900 ? (g.sw - g.cw) / 2 : g.sw * 0.5 - g.cw * 0.42; }
    function paint() {
      var g = geo(), scale = g.cw / SRC_W, travel = dist + carX;
      el.style.setProperty("--x", carX.toFixed(1) + "px");
      var deg = (travel / scale / R * 57.2958) % 360;
      wheels.forEach(function (w) { w.style.setProperty("--spin", deg.toFixed(1) + "deg"); });
      stage.style.setProperty("--lane", (-dist % 108).toFixed(1) + "px");
      stage.style.setProperty("--kerb", (-dist % 60).toFixed(1) + "px");
      stage.style.setProperty("--sx1", (-(dist * 0.06) % 600).toFixed(1) + "px");
      stage.style.setProperty("--sx2", (-(dist * 0.16) % 600).toFixed(1) + "px");
    }
    /* the skylines are 110% wide and repeat visually enough; keep their shift small */
    function frame(now) {
      if (!running) return;
      var dt = Math.min(0.05, (now - last) / 1000 || 0); last = now;
      boost *= Math.pow(0.12, dt);                /* scroll and taps fade out */
      var want = cruise + boost;
      v += (want - v) * Math.min(1, dt * 3);
      dist += v * dt;
      if (!arrived) { carX += (target - carX) * Math.min(1, dt * 2.2); if (Math.abs(target - carX) < 0.6) { carX = target; arrived = true; } }
      paint();
      requestAnimationFrame(frame);
    }
    function start() { if (running || reduce || !visible) return; running = true; last = performance.now(); requestAnimationFrame(frame); }
    function stop() { running = false; }
    function setup() {
      target = restX();
      if (reduce) { carX = target; arrived = true; paint(); return; }
      carX = -geo().cw - 40; arrived = false; paint();
      cruise = Math.max(70, geo().sw * 0.11);
      start();
    }
    window.addEventListener("resize", function () { target = restX(); if (reduce || arrived) { carX = target; paint(); } });
    if ("IntersectionObserver" in window) new IntersectionObserver(function (en) { visible = en[0].isIntersecting; if (visible) start(); else stop(); }).observe(stage);
    if (doc.classList.contains("ready")) setup();
    else new MutationObserver(function (m, o) { if (doc.classList.contains("ready")) { o.disconnect(); setTimeout(setup, 200); } }).observe(doc, { attributes: true, attributeFilter: ["class"] });
    el.addEventListener("click", function () {
      if (reduce) return;
      boost += cruise * 7;
      el.style.setProperty("--beam", "1"); setTimeout(function () { el.style.setProperty("--beam", "0"); }, 900);
      if (body.animate) body.animate([{ transform: "none" }, { transform: "translateY(-1.5%) rotate(-.8deg)" }, { transform: "none" }], { duration: 520, easing: "cubic-bezier(.22,1,.36,1)" });
    });
    var lastY = window.scrollY;
    return { scrollTo: function (y) { var d = Math.abs(y - lastY); lastY = y; boost = Math.min(boost + d * 6, cruise * 10); } };
  })();

  /* ---- buttons: ripple and magnetic pull ---- */
  document.addEventListener("pointerdown", function (e) {
    var b = e.target.closest(".btn"); if (!b || reduce) return;
    var r = b.getBoundingClientRect(), s = Math.max(r.width, r.height), sp = document.createElement("span");
    sp.className = "ripple"; sp.style.width = sp.style.height = s + "px";
    sp.style.left = (e.clientX - r.left - s / 2) + "px"; sp.style.top = (e.clientY - r.top - s / 2) + "px";
    b.appendChild(sp); setTimeout(function () { sp.remove(); }, 700);
  });
  if (fine && !reduce) {
    $$("[data-magnetic]").forEach(function (b) {
      b.addEventListener("pointermove", function (e) {
        var r = b.getBoundingClientRect();
        b.style.transform = "translate(" + ((e.clientX - r.left - r.width / 2) * 0.18).toFixed(1) + "px," + ((e.clientY - r.top - r.height / 2) * 0.3).toFixed(1) + "px)";
      });
      b.addEventListener("pointerleave", function () { b.style.transform = ""; });
    });
    /* cursor ring */
    var cur = $(".cursor"), cx = -100, cy = -100, tx = -100, ty = -100;
    if (cur) {
      document.addEventListener("pointermove", function (e) { tx = e.clientX; ty = e.clientY; doc.classList.add("has-cursor"); }, { passive: true });
      document.addEventListener("pointerover", function (e) { cur.classList.toggle("is-hover", !!e.target.closest("a,button,select,input,textarea,summary,.car")); });
      document.addEventListener("pointerleave", function () { doc.classList.remove("has-cursor"); });
      (function loop() { cx += (tx - cx) * 0.2; cy += (ty - cy) * 0.2; cur.style.transform = "translate3d(" + cx.toFixed(1) + "px," + cy.toFixed(1) + "px,0)"; requestAnimationFrame(loop); })();
    }
    /* card tilt and light */
    $$(".car").forEach(function (c) {
      var m = $(".car-media", c);
      c.addEventListener("pointerenter", function () { c.style.transition = "transform .18s ease-out, box-shadow .5s, border-color .3s, opacity .45s"; });
      c.addEventListener("pointermove", function (e) {
        var r = c.getBoundingClientRect(), px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
        c.style.transform = "perspective(900px) rotateY(" + ((px - .5) * 6).toFixed(2) + "deg) rotateX(" + ((.5 - py) * 5).toFixed(2) + "deg) translateY(-4px)";
        if (m) { m.style.setProperty("--mx", (px * 100).toFixed(0) + "%"); m.style.setProperty("--my", (py * 100).toFixed(0) + "%"); }
      });
      c.addEventListener("pointerleave", function () { c.style.transition = "transform .7s cubic-bezier(.22,1,.36,1), box-shadow .5s, border-color .3s, opacity .45s"; c.style.transform = ""; });
    });
  }


  /* ---- hours picker on each car: price follows the hours ---- */
  function naira(n) { return "\u20A6" + Number(n).toLocaleString("en-US"); }
  $$(".car").forEach(function (c) {
    var hp = $(".hours", c); if (!hp) return;
    var pill = $(".hours-pill", hp), btns = $$("button", hp), pr = $("[data-price]", c), hr = $("[data-hours]", c), book = $("[data-book]", c), table = $("table.tiers", c);
    function pick(b, animate) {
      btns.forEach(function (x) { x.setAttribute("aria-checked", x === b ? "true" : "false"); });
      pill.style.left = b.offsetLeft + "px"; pill.style.width = b.offsetWidth + "px";
      var h = b.getAttribute("data-h");
      if (pr) { pr.textContent = naira(b.getAttribute("data-p")); if (animate && !reduce) { pr.classList.remove("tick"); void pr.offsetWidth; pr.classList.add("tick"); } }
      if (hr) hr.textContent = h;
      if (book) book.setAttribute("href", book.getAttribute("href").replace(/hours=[^&#]*/, "hours=" + h));
      if (table) { var col = btns.indexOf(b) + 1; $$("tr", table).forEach(function (tr) { Array.prototype.forEach.call(tr.children, function (td, i) { td.classList.toggle("is-col", i === col); }); }); }
    }
    btns.forEach(function (b) {
      b.addEventListener("click", function (e) { e.stopPropagation(); pick(b, true); });
      b.addEventListener("keydown", function (e) {
        var i = btns.indexOf(b), n = e.key === "ArrowRight" ? i + 1 : e.key === "ArrowLeft" ? i - 1 : -1;
        if (n >= 0 && n < btns.length) { e.preventDefault(); btns[n].focus(); pick(btns[n], true); }
      });
    });
    var start = btns.filter(function (b) { return b.getAttribute("aria-checked") === "true"; })[0] || btns[btns.length - 1];
    requestAnimationFrame(function () { pick(start, false); });
    window.addEventListener("resize", function () { var on = btns.filter(function (b) { return b.getAttribute("aria-checked") === "true"; })[0]; if (on) pick(on, false); });
  });

  /* ---- car rail on the home page ---- */
  var rail = $(".rail");
  if (rail) {
    var bar = $(".rail-bar"), prev = $('[data-rail="-1"]'), next = $('[data-rail="1"]');
    function railUpdate() {
      var max = rail.scrollWidth - rail.clientWidth, p = max > 0 ? rail.scrollLeft / max : 1;
      if (bar) bar.style.setProperty("--rp", (0.15 + p * 0.85).toFixed(3));
      if (prev) prev.disabled = rail.scrollLeft < 4;
      if (next) next.disabled = rail.scrollLeft > max - 4;
    }
    rail.addEventListener("scroll", railUpdate, { passive: true }); railUpdate();
    $$("[data-rail]").forEach(function (b) {
      b.addEventListener("click", function () { var card = $(".car", rail); rail.scrollBy({ left: (+b.getAttribute("data-rail")) * (card ? card.offsetWidth + 20 : 300) * (innerWidth > 900 ? 2 : 1), behavior: reduce ? "auto" : "smooth" }); });
    });
    rail.addEventListener("keydown", function (e) { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); rail.scrollBy({ left: (e.key === "ArrowRight" ? 1 : -1) * 320, behavior: "smooth" }); } });
    if (fine) {
      var down = false, sx = 0, sl = 0, moved = 0;
      rail.addEventListener("pointerdown", function (e) { if (e.target.closest("a,button")) return; down = true; moved = 0; sx = e.clientX; sl = rail.scrollLeft; });
      window.addEventListener("pointermove", function (e) { if (!down) return; var dx = e.clientX - sx; moved = Math.abs(dx); if (moved > 4) rail.classList.add("is-drag"); rail.scrollLeft = sl - dx; });
      window.addEventListener("pointerup", function () { if (!down) return; down = false; setTimeout(function () { rail.classList.remove("is-drag"); }, 0); });
    }
  }

  /* ---- cars page: filter tabs with a sliding pill ---- */
  var tabs = $(".tabs");
  if (tabs) {
    var pill = $(".tab-pill", tabs), list = $("#car-list");
    function movePill(t) { pill.style.left = t.offsetLeft + "px"; pill.style.width = t.offsetWidth + "px"; pill.style.top = t.offsetTop + "px"; pill.style.height = t.offsetHeight + "px"; }
    function show(g) {
      $$(".tab", tabs).forEach(function (t) { var on = t.getAttribute("data-filter") === g; t.classList.toggle("is-on", on); if (on) movePill(t); });
      $$(".car", list).forEach(function (c) {
        var keep = g === "all" || c.getAttribute("data-group") === g;
        if (keep) { c.classList.remove("is-gone"); requestAnimationFrame(function () { c.classList.remove("is-out"); c.classList.add("in"); }); }
        else { c.classList.add("is-out"); setTimeout(function () { if (c.classList.contains("is-out")) c.classList.add("is-gone"); }, reduce ? 0 : 420); }
      });
    }
    $$(".tab", tabs).forEach(function (t) { t.addEventListener("click", function () { show(t.getAttribute("data-filter")); }); });
    requestAnimationFrame(function () { movePill($(".tab.is-on", tabs)); });
    window.addEventListener("resize", function () { movePill($(".tab.is-on", tabs)); });
    var hash = location.hash.slice(1), target = hash && document.getElementById(hash);
    if (target && target.classList.contains("car")) setTimeout(function () { target.classList.add("in"); target.scrollIntoView({ block: "center" }); }, 300);
  }

  /* ---- photo gallery ---- */
  var gal = $("#gallery");
  if (gal && typeof gal.showModal === "function") {
    var anyImg = $('img[src*="assets/img/cars/"]'), imgBase = anyImg ? anyImg.getAttribute("src").replace(/[^\/]+$/, "") : "/assets/img/cars/";
    var track = $(".gallery-track", gal), count = $(".gallery-count", gal), title = $(".gallery-title", gal), book = $(".gallery-book", gal), n = 0;
    function idx() { return Math.round(track.scrollLeft / Math.max(1, track.clientWidth)); }
    function setCount() { count.textContent = (idx() + 1) + " / " + n; }
    function open(card, start) {
      var names = (card.getAttribute("data-gallery") || "").split(",").filter(Boolean); if (!names.length) return;
      n = names.length; title.textContent = card.getAttribute("data-title");
      var bl = $(".car-foot a", card); if (bl) book.setAttribute("href", bl.getAttribute("href"));
      track.innerHTML = "";
      names.forEach(function (nm) { var im = new Image(); im.src = imgBase + nm + ".jpg"; im.alt = card.getAttribute("data-title"); track.appendChild(im); });
      gal.showModal();
      requestAnimationFrame(function () { track.scrollLeft = (start || 0) * track.clientWidth; setCount(); });
    }
    track.addEventListener("scroll", setCount, { passive: true });
    $$("[data-g]", gal).forEach(function (b) { b.addEventListener("click", function () { track.scrollTo({ left: (idx() + (+b.getAttribute("data-g"))) * track.clientWidth, behavior: "smooth" }); }); });
    $(".gallery-close", gal).addEventListener("click", function () { gal.close(); });
    gal.addEventListener("click", function (e) { if (e.target === gal) gal.close(); });
    gal.addEventListener("keydown", function (e) { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { var b = $('[data-g="' + (e.key === "ArrowRight" ? 1 : -1) + '"]', gal); if (b) b.click(); } });
    $$(".car").forEach(function (c) {
      var z = $(".car-zoom", c); if (z) z.addEventListener("click", function () { open(c, 0); });
      var mi = $(".car-media > img", c); if (mi) mi.addEventListener("click", function () { if (!(rail && rail.classList.contains("is-drag"))) open(c, 0); });
      $$(".car-thumbs img", c).forEach(function (t, i) { t.addEventListener("click", function () { open(c, i + 1); }); });
    });
  }

  /* ---- FAQ: smooth open and close ---- */
  $$(".qa").forEach(function (d) {
    var s = $("summary", d), p = $("p", d); if (!s || !p || reduce) return;
    var wrap = document.createElement("div"); wrap.className = "qa-body"; p.parentNode.insertBefore(wrap, p); wrap.appendChild(p);
    s.addEventListener("click", function (e) {
      e.preventDefault();
      if (d.open) { wrap.style.height = wrap.scrollHeight + "px"; requestAnimationFrame(function () { wrap.style.height = "0px"; }); setTimeout(function () { d.open = false; wrap.style.height = ""; }, 450); }
      else { d.open = true; wrap.style.height = "0px"; requestAnimationFrame(function () { wrap.style.height = wrap.scrollHeight + "px"; }); setTimeout(function () { wrap.style.height = ""; }, 460); }
    });
  });

  /* ---- visitor counts: tell Google Analytics about WhatsApp taps ---- */
  function gaEvent(name, params) { try { if (typeof window.gtag === "function") window.gtag("event", name, Object.assign({ transport_type: "beacon" }, params || {})); } catch (e) {} }
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href*="wa.me"]');
    if (a) gaEvent("whatsapp_click", { page: location.pathname });
  });

  /* ---- booking form: opens WhatsApp with the details filled in ---- */
  var form = $("#book-form");
  if (form) {
    var city = form.elements.city, car2 = form.elements.car, hoursSel = form.elements.hours, est = $("#estimate");
    var prices = {}; try { prices = JSON.parse(form.getAttribute("data-prices")) || {}; } catch (e) {}
    var qs = new URLSearchParams(location.search), pre = qs.get("car"), preH = qs.get("hours");
    if (pre) for (var i = 0; i < car2.options.length; i++) if (car2.options[i].value === pre) car2.selectedIndex = i;
    function syncHours() {
      var ib = city && city.value === "Ibadan", p = ib ? null : prices[car2.value];
      Array.prototype.forEach.call(hoursSel.options, function (o) {
        if (/^\d+$/.test(o.value)) {
          var base = o.value + " hours"; o.textContent = !ib && p && p[o.value] ? base + "  \u00B7  " + naira(p[o.value]) : base;
        }
      });
      if (hoursSel.selectedOptions[0] && hoursSel.selectedOptions[0].disabled) hoursSel.value = "";
      var h = hoursSel.value;
      if (p && p[h]) { est.textContent = "From " + naira(p[h]) + " for " + h + " hours"; var sm = document.createElement("small"); sm.textContent = "We confirm your exact price on WhatsApp."; est.appendChild(sm); est.hidden = false; }
      else if (ib && car2.value) { est.textContent = "We send Ibadan prices on WhatsApp."; est.hidden = false; }
      else if (car2.value && h && h !== "unsure") { est.textContent = "We send your price for this on WhatsApp."; est.hidden = false; }
      else est.hidden = true;
    }
    if (preH) hoursSel.value = preH;
    if (city) city.addEventListener("change", syncHours); car2.addEventListener("change", syncHours); hoursSel.addEventListener("change", syncHours); syncHours();
    var t = new Date();
    form.elements.date.min = t.getFullYear() + "-" + String(t.getMonth() + 1).padStart(2, "0") + "-" + String(t.getDate()).padStart(2, "0");
    var niceDate = function (v) { if (!v) return ""; var p = v.split("-"); return new Date(+p[0], +p[1] - 1, +p[2]).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" }); };
    var niceTime = function (v) { if (!v) return ""; var p = v.split(":"), h = +p[0]; return (h % 12 || 12) + ":" + p[1] + " " + (h >= 12 ? "pm" : "am"); };
    var err = $("#form-error"), sendBtn = $('button[type="submit"]', form), sendHTML = sendBtn.innerHTML;
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var ok = true;
      ["name", "car", "date", "time", "hours", "from"].forEach(function (nm) {
        var el = form.elements[nm], bad = !el.value.trim();
        el.classList.toggle("invalid", bad); el.setAttribute("aria-invalid", bad ? "true" : "false");
        if (bad && ok) { el.focus(); ok = false; }
      });
      err.hidden = ok; if (!ok) { err.style.animation = "none"; void err.offsetWidth; err.style.animation = ""; return; }
      var f = form.elements, lines = ["Hi Zenvoy, I'd like to book a ride.", "",
        "Name: " + f.name.value.trim(), "City: " + (city ? city.value : "Lagos"), "Car: " + car2.options[car2.selectedIndex].text,
        "Date: " + niceDate(f.date.value), "Pickup time: " + niceTime(f.time.value), "How long: " + (/^\d+$/.test(hoursSel.value) ? hoursSel.value + " hours" : hoursSel.options[hoursSel.selectedIndex].text), "Pickup place: " + f.from.value.trim()];
      if (f.to.value.trim()) lines.push("Going to: " + f.to.value.trim());
      if (f.note.value.trim()) lines.push("Note: " + f.note.value.trim());
      gaEvent("booking_form_sent", { car: car2.value, city: city ? city.value : "Lagos" });
      var url = "https://wa.me/" + form.getAttribute("data-phone") + "?text=" + encodeURIComponent(lines.join("\n"));
      sendBtn.classList.add("is-sent"); sendBtn.textContent = "Opening WhatsApp\u2026";
      setTimeout(function () { sendBtn.classList.remove("is-sent"); sendBtn.innerHTML = sendHTML; }, 3500);
      var w = window.open(url, "_blank", "noopener"); if (!w) location.href = url;
    });
  }

  onScroll();
})();
