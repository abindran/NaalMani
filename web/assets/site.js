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

  function navTo(selector) {
    var link = document.querySelector(selector);
    if (link && link.getAttribute("href")) {
      window.location.href = link.getAttribute("href");
    }
  }

  function focusInField() {
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
  }

  document.addEventListener("keydown", function (event) {
    if (focusInField()) {
      return;
    }
    if (event.key === "ArrowLeft") {
      navTo("[data-nav-prev]");
    }
    if (event.key === "ArrowRight") {
      navTo("[data-nav-next]");
    }
  });

  var touchStartX = null;
  var touchStartY = null;
  document.addEventListener(
    "touchstart",
    function (event) {
      if (focusInField() || !event.changedTouches || !event.changedTouches.length) {
        touchStartX = null;
        touchStartY = null;
        return;
      }
      touchStartX = event.changedTouches[0].clientX;
      touchStartY = event.changedTouches[0].clientY;
    },
    { passive: true }
  );
  document.addEventListener(
    "touchend",
    function (event) {
      if (touchStartX === null || touchStartY === null || focusInField()) {
        return;
      }
      if (!event.changedTouches || !event.changedTouches.length) {
        return;
      }
      var dx = event.changedTouches[0].clientX - touchStartX;
      var dy = event.changedTouches[0].clientY - touchStartY;
      touchStartX = null;
      touchStartY = null;
      if (Math.abs(dx) < 56 || Math.abs(dx) < Math.abs(dy) * 1.5) {
        return;
      }
      if (dx > 0) {
        navTo("[data-nav-prev]");
      } else {
        navTo("[data-nav-next]");
      }
    },
    { passive: true }
  );
})();
