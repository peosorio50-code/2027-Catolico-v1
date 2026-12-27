/* Meu Santo do Ano: mostra a notificação da oração do dia e abre a página da assinante ao tocar. Não guarda nada. */
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(clients.claim()));
self.addEventListener("push", e => {
  let d = {}; try { d = e.data.json(); } catch (x) {}
  e.waitUntil(self.registration.showNotification(d.t || "A sua oração de hoje", { body: d.b || "", icon: "icone-192.png", badge: "icone-192.png", tag: "oracao-do-dia", data: d.u || "minha.html" }));
});
self.addEventListener("notificationclick", e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({ type: "window", includeUncontrolled: true }).then(v => { const j = v.find(c => c.url.includes("/minha")); return j ? j.focus().then(c => c.navigate ? c.navigate(e.notification.data) : c) : clients.openWindow(e.notification.data); }));
});
