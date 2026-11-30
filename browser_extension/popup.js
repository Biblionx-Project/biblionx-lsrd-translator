(() => {
  "use strict";

  const DEFAULTS = { apiBase: "http://127.0.0.1:8000", speed: 1 };
  const $ = (id) => document.getElementById(id);
  const status = $("status");

  function fmt(v) { return `${Number(v)}x`; }

  chrome.storage.sync.get(DEFAULTS).then((s) => {
    $("apiBase").value = s.apiBase;
    $("speed").value = s.speed;
    $("speedOut").textContent = fmt(s.speed);
  });

  $("speed").addEventListener("input", (e) => { $("speedOut").textContent = fmt(e.target.value); });

  $("form").addEventListener("submit", async (e) => {
    e.preventDefault();
    let base = $("apiBase").value.trim().replace(/\/+$/, "");
    try {
      const u = new URL(base);
      if (!/^https?:$/.test(u.protocol)) throw new Error("protocol");
      base = u.origin + (u.pathname === "/" ? "" : u.pathname.replace(/\/+$/, ""));
    } catch {
      status.className = "err";
      status.textContent = "Escribe una URL válida que use http o https.";
      return;
    }
    const local = ["127.0.0.1", "localhost", "[::1]"].includes(new URL(base).hostname);
    if (!local) {
      if (!base.startsWith("https://")) {
        status.className = "err";
        status.textContent = "Los servidores remotos requieren https://. El protocolo http solo se permite para el equipo local.";
        return;
      }
      const pattern = new URL(base).origin + "/*";
      let granted = false;
      try {
        granted = await chrome.permissions.contains({ origins: [pattern] })
          || await chrome.permissions.request({ origins: [pattern] });
      } catch { granted = false; }
      if (!granted) {
        status.className = "err";
        status.textContent = "Se denegó el permiso para ese servidor; no se guardó la configuración.";
        return;
      }
    }
    await chrome.storage.sync.set({ apiBase: base, speed: Number($("speed").value) });
    status.className = "ok";
    status.textContent = local ? "Configuración guardada." : "Configuración guardada. Se concedió acceso al servidor remoto.";
  });
})();
