/* Woodland site behaviour: mobile menu, gallery filter + lightbox, CFT calculator, WhatsApp enquiry form. */
(() => {
  // mobile menu
  const burger = document.querySelector(".burger"), menu = document.getElementById("menu");
  if (burger && menu) {
    burger.addEventListener("click", () => {
      const open = menu.classList.toggle("open");
      burger.setAttribute("aria-expanded", open);
      document.documentElement.style.overflow = open ? "hidden" : "";
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && menu.classList.contains("open")) burger.click();
    });
  }

  // gallery filters
  const filters = document.querySelectorAll(".filters button");
  filters.forEach((b) => b.addEventListener("click", () => {
    const f = b.dataset.f;
    filters.forEach((x) => { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b); });
    document.querySelectorAll(".gi").forEach((g) => g.classList.toggle("hide", f !== "all" && g.dataset.c !== f));
    const empty = document.querySelector(".gempty");
    if (empty) empty.classList.toggle("hide", !(f === "premises" || f === "all"));
  }));

  // lightbox
  const lb = document.getElementById("lb");
  if (lb) {
    document.querySelectorAll(".gi button").forEach((b) => b.addEventListener("click", () => {
      lb.querySelector("img").src = b.dataset.full;
      lb.querySelector("img").alt = b.getAttribute("aria-label");
      lb.querySelector("p").textContent = b.getAttribute("aria-label");
      lb.showModal();
    }));
    lb.addEventListener("click", (e) => { if (e.target === lb || e.target.classList.contains("lb-x")) lb.close(); });
  }

  // CFT calculator
  const calc = document.getElementById("cft");
  if (calc) {
    const ml = calc.dataset.lang === "ml";
    const out = document.getElementById("cft-out"), wa = document.getElementById("cft-wa");
    const num = (n) => parseFloat(calc.elements[n].value) || 0;
    const update = () => {
      const lenIn = calc.elements.lu.value === "ft" ? num("l") * 12 : num("l");
      const cft = (lenIn * num("w") * num("t") / 1728) * Math.max(1, Math.round(num("n")) || 1);
      out.textContent = cft.toFixed(3) + " CFT";
      const u = calc.elements.lu.value === "ft" ? (ml ? "അടി" : "ft") : (ml ? "ഇഞ്ച്" : "in");
      const msg = ml
        ? `ഹലോ വുഡ്‌ലാൻഡ്, എനിക്ക് വില അറിയണം. നീളം ${num("l")} ${u}, വീതി ${num("w")} ഇഞ്ച്, കനം ${num("t")} ഇഞ്ച്, ${num("n")} കഷണം (ഏകദേശം ${cft.toFixed(2)} CFT). തടി ഇനം: `
        : `Hello Woodland, I would like a price. Length ${num("l")} ${u}, width ${num("w")} in, thickness ${num("t")} in, ${num("n")} piece(s) (about ${cft.toFixed(2)} CFT). Species: `;
      wa.href = `https://wa.me/${calc.dataset.wa}?text=` + encodeURIComponent(msg);
    };
    calc.addEventListener("input", update);
    calc.addEventListener("submit", (e) => e.preventDefault());
    update();
  }

  // enquiry form -> WhatsApp
  const form = document.getElementById("eform");
  if (form) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const ml = form.dataset.lang === "ml", f = form.elements;
      const lines = ml
        ? [`ഹലോ വുഡ്‌ലാൻഡ്, ഞാൻ ${f.name.value}.`, `വിഷയം: ${f.topic.value}`, f.loc.value && `സ്ഥലം: ${f.loc.value}`, f.phone.value && `ഫോൺ: ${f.phone.value}`, f.msg.value]
        : [`Hello Woodland, this is ${f.name.value}.`, `About: ${f.topic.value}`, f.loc.value && `Location: ${f.loc.value}`, f.phone.value && `Phone: ${f.phone.value}`, f.msg.value];
      const url = `https://wa.me/${form.dataset.wa}?text=` + encodeURIComponent(lines.filter(Boolean).join("\n"));
      let a = form.querySelector(".wa-fallback");
      if (!a) {
        a = document.createElement("a");
        a.className = "btn wa wa-fallback"; a.target = "_blank"; a.rel = "noopener";
        a.style.marginTop = "12px";
        a.textContent = ml ? "WhatsApp തുറന്നില്ലെങ്കിൽ ഇവിടെ ടാപ്പ് ചെയ്യുക" : "WhatsApp didn't open? Tap here";
        form.appendChild(a);
      }
      a.href = url;
      try { window.open(url, "_blank", "noopener"); } catch (err) {}
    });
  }
})();
