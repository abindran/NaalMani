(function () {
  var cue = document.querySelector("[data-fallback-cue]");
  if (cue) {
    var params = new URLSearchParams(window.location.search);
    if (params.get("fallback") === "1") {
      cue.classList.add("is-visible");
    }
  }

  var picker = document.querySelector("[data-date-picker]");
  if (picker) {
    picker.addEventListener("change", function () {
      var value = picker.value;
      if (!value) {
        return;
      }
      if (value < picker.min || value > picker.max) {
        return;
      }
      window.location.href = "/" + value + "/";
    });
  }

  document.addEventListener("keydown", function (event) {
    var tag = (event.target && event.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") {
      return;
    }
    if (event.key === "ArrowLeft") {
      var prev = document.querySelector("[data-nav-prev]");
      if (prev && prev.getAttribute("href")) {
        window.location.href = prev.getAttribute("href");
      }
    }
    if (event.key === "ArrowRight") {
      var next = document.querySelector("[data-nav-next]");
      if (next && next.getAttribute("href")) {
        window.location.href = next.getAttribute("href");
      }
    }
  });
})();
