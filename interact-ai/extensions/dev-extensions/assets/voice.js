(function () {
  var ROOT_ID = "interact-ai-voice-root";

  function load() {
    var root = document.getElementById(ROOT_ID);
    if (!root || root.getAttribute("data-loaded") === "1") return;

    var src = root.getAttribute("data-script-src");
    if (!src) return;

    root.setAttribute("data-loaded", "1");
    var script = document.createElement("script");
    script.src = src;
    script.async = true;
    document.head.appendChild(script);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", load);
  } else {
    load();
  }
})();
