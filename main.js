/* Get Out Aviation site: menu, staff-only aircraft specs, Palmer weather, message form. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // menu (phones)
  var hdr = $(".hdr"), tog = $(".nav-toggle");
  if (tog) tog.addEventListener("click", function () {
    var open = hdr.classList.toggle("open");
    tog.setAttribute("aria-expanded", open ? "true" : "false");
  });
  $$(".dd-open").forEach(function (b) {
    b.addEventListener("click", function () { b.parentNode.classList.toggle("show"); });
  });
  $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // aircraft specs: only for signed-in GOA staff (the public pages carry tail and photo only)
  var cards = $$("[data-ac]");
  if (cards.length) {
    fetch("/api/goa/staff/aircraft", { credentials: "same-origin", headers: { Accept: "application/json" }, cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.aircraft) return;
        var by = {};
        d.aircraft.forEach(function (a) { by[a.id] = a; });
        cards.forEach(function (el) {
          var a = by[el.getAttribute("data-ac")];
          if (!a) return;
          var set = function (f, v) { $$('[data-f="' + f + '"]', el).forEach(function (n) { n.textContent = v || ""; }); };
          set("ymm", [a.year, a.make, a.model].filter(Boolean).join(" ") + (a.serial ? " · S/N " + a.serial : ""));
          set("engine", a.engine);
          set("hours", a.hours);
          set("status", a.status_label);
          $$("[data-staff]", el).forEach(function (n) { if ($("[data-f]", n).textContent) n.hidden = false; });
        });
      })
      .catch(function () {});
  }

  // weather (PAAQ METAR, cached on the server)
  var wx = $$("[data-weather]");
  if (wx.length) {
    fetch("/api/goa/public/weather", { headers: { Accept: "application/json" } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (w) {
        wx.forEach(function (box) {
          var set = function (k, v) { var n = $('[data-w="' + k + '"]', box); if (n) n.textContent = v; };
          if (!w || !w.ok) { set("sky", "Weather unavailable right now"); return; }
          set("temp", w.temp_f != null ? Math.round(w.temp_f) + "°F" : "--");
          set("sky", w.sky || "");
          set("wind", w.wind || "--");
          set("vis", w.vis || "--");
          set("alt", w.alt || "--");
          set("obs", w.observed ? "Observed " + w.observed : "");
        });
      })
      .catch(function () {
        wx.forEach(function (box) { var n = $('[data-w="sky"]', box); if (n) n.textContent = "Weather unavailable right now"; });
      });
  }

  // booking form
  $$("[data-book]").forEach(function (form) {
    var msg = $(".form-msg", form), btn = $("button[type=submit]", form);
    var loadToken = function () {
      return fetch("/api/goa/public/form-token").then(function (r) { return r.json(); })
        .then(function (d) { form.elements.ft.value = d.ft || ""; }).catch(function () {});
    };
    loadToken();
    if (location.search.indexOf("sent=1") >= 0) { msg.textContent = "Thanks! We got your message and will be in touch soon."; msg.className = "form-msg ok"; }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      msg.textContent = "Sending…"; msg.className = "form-msg"; btn.disabled = true;
      var body = new URLSearchParams(new FormData(form));
      fetch(form.action, { method: "POST", body: body, headers: { Accept: "application/json" } })
        .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
        .then(function (res) {
          if (res.ok && res.d.ok) {
            form.reset(); loadToken();
            msg.textContent = res.d.message || "Thanks! We got your message and will be in touch soon."; msg.className = "form-msg ok";
          } else {
            msg.textContent = (res.d && (res.d.error || res.d.detail)) || "That didn't send. Please try again or email us."; msg.className = "form-msg bad";
          }
        })
        .catch(function () { msg.textContent = "That didn't send. Please try again or email us."; msg.className = "form-msg bad"; })
        .then(function () { btn.disabled = false; });
    });
  });
})();
