/* Google Analytics with a consent choice. Loaded on every page. */
(function () {
  var ID = "G-TWTSPKZRXB";
  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = gtag;

  var saved = null;
  try { saved = localStorage.getItem("pf-consent"); } catch (e) {}

  // Until a visitor chooses: denied in the EEA, UK and Switzerland, allowed elsewhere.
  var REGIONS = ["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","CH","GB"];
  gtag("consent", "default", { analytics_storage: "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", region: REGIONS });
  gtag("consent", "default", { analytics_storage: "granted", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
  if (saved === "granted" || saved === "denied") gtag("consent", "update", { analytics_storage: saved });

  function load() {
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
    document.head.appendChild(s);
    gtag("js", new Date());
    gtag("config", ID);
  }
  if (document.readyState === "complete") setTimeout(load, 0);
  else window.addEventListener("load", function () { setTimeout(load, 0); });

  function choose(value) {
    try { localStorage.setItem("pf-consent", value); } catch (e) {}
    gtag("consent", "update", { analytics_storage: value });
    var b = document.getElementById("pf-consent");
    if (b) b.remove();
  }

  function banner() {
    if (document.getElementById("pf-consent")) return;
    var d = document.createElement("div");
    d.id = "pf-consent";
    d.setAttribute("role", "dialog");
    d.setAttribute("aria-label", "Cookie choice");
    d.style.cssText = "position:fixed;left:16px;right:16px;bottom:16px;max-width:560px;margin:0 auto;z-index:50;background:#1C222B;border:1px solid rgba(255,255,255,.14);border-radius:14px;padding:16px 18px;color:#D5D8DD;font:14px/1.5 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;box-shadow:0 12px 40px rgba(0,0,0,.5);display:flex;gap:14px;align-items:center;flex-wrap:wrap";
    d.innerHTML = '<span style="flex:1 1 260px">We use Google Analytics to count visits and improve this site. <a href="privacy.html" style="color:#FF5A3C">Privacy policy</a></span>' +
      '<span style="display:flex;gap:8px"><button id="pf-no" style="height:38px;padding:0 16px;border-radius:10px;border:1px solid rgba(255,255,255,.14);background:#2A323E;color:#F4F2EE;font:600 14px system-ui;cursor:pointer">Decline</button>' +
      '<button id="pf-yes" style="height:38px;padding:0 16px;border-radius:10px;border:1px solid #FF5A3C;background:#FF5A3C;color:#1d0b06;font:600 14px system-ui;cursor:pointer">Accept</button></span>';
    document.body.appendChild(d);
    document.getElementById("pf-yes").onclick = function () { choose("granted"); };
    document.getElementById("pf-no").onclick = function () { choose("denied"); };
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (!saved) banner();
    var links = document.querySelectorAll("[data-cookie-settings]");
    for (var i = 0; i < links.length; i++) {
      links[i].addEventListener("click", function (e) { e.preventDefault(); banner(); });
    }
  });
})();
