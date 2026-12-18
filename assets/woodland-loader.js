/* Woodland loader: hides after the page has loaded. Shown once per visit (session).
   Add ?loader to the URL to keep it on screen for review. */
(() => {
  const loader = document.getElementById("woodland-loader");
  if (!loader) return;
  if (/[?&]loader\b/.test(location.search)) return;           // review mode
  document.documentElement.classList.add("wl-lock");
  const minimumDisplayMs = 1000;                               // lets the log-to-plank cut finish once
  const start = performance.now();
  let done = false;
  const hide = () => {
    if (done) return; done = true;
    setTimeout(() => {
      loader.classList.add("is-hidden");
      document.documentElement.classList.remove("wl-lock");
      try { sessionStorage.setItem("wlSeen", "1"); } catch (e) {}
      setTimeout(() => loader.remove(), 700);
    }, Math.max(0, minimumDisplayMs - (performance.now() - start)));
  };
  if (document.readyState === "complete") hide();
  else window.addEventListener("load", hide, { once: true });
  setTimeout(hide, 8000);                                      // safety: never trap visitors
})();
