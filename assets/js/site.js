/* Zenvoy: menu, and the booking form that opens WhatsApp with the details filled in. */
(function () {
  var btn = document.querySelector(".menu-btn"), nav = document.getElementById("nav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (ev) {
      if (ev.target.closest("a")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); }
    });
  }
  var y = document.querySelector("[data-year]"); if (y) y.textContent = new Date().getFullYear();

  var form = document.getElementById("book-form");
  if (!form) return;
  var car = form.elements.car;
  var pre = new URLSearchParams(location.search).get("car");
  if (pre) for (var i = 0; i < car.options.length; i++) if (car.options[i].value === pre) car.selectedIndex = i;
  var date = form.elements.date;
  var t = new Date(); date.min = t.getFullYear() + "-" + String(t.getMonth() + 1).padStart(2, "0") + "-" + String(t.getDate()).padStart(2, "0");

  function niceDate(v) {
    if (!v) return "";
    var p = v.split("-"), d = new Date(+p[0], +p[1] - 1, +p[2]);
    return d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  }
  function niceTime(v) {
    if (!v) return "";
    var p = v.split(":"), h = +p[0], m = p[1], ap = h >= 12 ? "pm" : "am";
    h = h % 12 || 12; return h + ":" + m + " " + ap;
  }
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var need = ["name", "car", "date", "time", "from"], ok = true;
    need.forEach(function (n) {
      var el = form.elements[n], bad = !el.value.trim();
      el.classList.toggle("invalid", bad); el.setAttribute("aria-invalid", bad ? "true" : "false");
      if (bad && ok) { el.focus(); ok = false; }
    });
    document.getElementById("form-error").hidden = ok;
    if (!ok) return;
    var f = form.elements, carText = car.options[car.selectedIndex].text;
    var lines = [
      "Hi Zenvoy, I'd like to book a ride.", "",
      "Name: " + f.name.value.trim(),
      "Car: " + carText,
      "Date: " + niceDate(f.date.value),
      "Pickup time: " + niceTime(f.time.value),
      "Pickup place: " + f.from.value.trim()
    ];
    if (f.to.value.trim()) lines.push("Going to: " + f.to.value.trim());
    if (f.note.value.trim()) lines.push("Note: " + f.note.value.trim());
    var url = "https://wa.me/" + form.getAttribute("data-phone") + "?text=" + encodeURIComponent(lines.join("\n"));
    window.open(url, "_blank", "noopener") || (location.href = url);
  });
})();
