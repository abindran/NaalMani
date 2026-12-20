(function () {
  var page = document.querySelector("[data-page]");
  var cue = document.querySelector("[data-fallback-cue]");
  var params = new URLSearchParams(window.location.search);
  if (cue && params.get("fallback") === "1") {
    cue.classList.add("is-visible");
  }

  var MONTHS = [
    "2027-01","2027-02","2027-03","2027-04","2027-05","2027-06",
    "2027-07","2027-08","2027-09","2027-10","2027-11","2027-12"
  ];

  function monthFromDate(iso) {
    return iso && iso.length >= 7 ? iso.slice(0, 7) : "2027-01";
  }

  function setDailyImage() {
    if (!page) return;
    var img = page.querySelector("[data-sheet-image]");
    if (!img) return;
    img.setAttribute("src", page.getAttribute("data-daily-src") || "");
    img.setAttribute("width", page.getAttribute("data-daily-width") || "");
    img.setAttribute("height", page.getAttribute("data-daily-height") || "");
    img.setAttribute("alt", page.getAttribute("data-daily-alt") || "");
    var iso = page.getAttribute("data-date") || "";
    var download = document.querySelector("[data-sheet-download]");
    if (download && iso) {
      download.setAttribute("href", "/images/" + iso + ".webp");
      download.setAttribute("download", "naalmani-" + iso + ".webp");
    }
    page.setAttribute("data-print", "portrait");
  }

  function setMonthlyImage(month) {
    if (!page) return;
    var img = page.querySelector("[data-sheet-image]");
    if (!img) return;
    img.setAttribute("src", "/monthly/" + month + ".webp");
    img.setAttribute("width", page.getAttribute("data-monthly-width") || "");
    img.setAttribute("height", page.getAttribute("data-monthly-height") || "");
    img.setAttribute("alt", "நாள்மணி மாதாந்திர தாள் — " + month);
  }

  function syncMonthControls(month) {
    var picker = document.querySelector("[data-month-picker]");
    if (picker) picker.value = month;
    var idx = MONTHS.indexOf(month);
    var prev = document.querySelector("[data-month-prev]");
    var next = document.querySelector("[data-month-next]");
    if (prev) {
      if (idx > 0) {
        prev.setAttribute("href", "#monthly/" + MONTHS[idx - 1]);
        prev.removeAttribute("aria-disabled");
        prev.classList.remove("nav-disabled");
        prev.classList.add("nav-link");
      } else {
        prev.removeAttribute("href");
        prev.setAttribute("aria-disabled", "true");
        prev.classList.add("nav-disabled");
        prev.classList.remove("nav-link");
      }
    }
    if (next) {
      if (idx >= 0 && idx < MONTHS.length - 1) {
        next.setAttribute("href", "#monthly/" + MONTHS[idx + 1]);
        next.removeAttribute("aria-disabled");
        next.classList.remove("nav-disabled");
        next.classList.add("nav-link");
      } else {
        next.removeAttribute("href");
        next.setAttribute("aria-disabled", "true");
        next.classList.add("nav-disabled");
        next.classList.remove("nav-link");
      }
    }
    var download = document.querySelector("[data-sheet-download]");
    if (download) {
      download.setAttribute("href", "/monthly/" + month + ".webp");
      download.setAttribute("download", "naalmani-" + month + ".webp");
    }
    if (page) page.setAttribute("data-print", "landscape");
  }

  function setView(view, month) {
    if (!page) return;
    var nextView = view === "monthly" ? "monthly" : "daily";
    var nextMonth = month || page.getAttribute("data-month") || monthFromDate(page.getAttribute("data-date"));
    if (MONTHS.indexOf(nextMonth) < 0) nextMonth = "2027-01";
    page.setAttribute("data-view", nextView);
    page.setAttribute("data-month", nextMonth);
    var dailyBtn = document.querySelector('[data-view-btn="daily"]');
    var monthlyBtn = document.querySelector('[data-view-btn="monthly"]');
    if (dailyBtn) dailyBtn.classList.toggle("is-active", nextView === "daily");
    if (monthlyBtn) monthlyBtn.classList.toggle("is-active", nextView === "monthly");
    if (nextView === "monthly") {
      setMonthlyImage(nextMonth);
      syncMonthControls(nextMonth);
    } else {
      setDailyImage();
    }
  }

  function applyLocation() {
    var hash = window.location.hash || "";
    var match = hash.match(/^#monthly\/(2027-(?:0[1-9]|1[0-2]))$/);
    if (match) {
      setView("monthly", match[1]);
      return;
    }
    if (params.get("view") === "monthly") {
      var qMonth = params.get("month") || monthFromDate(page && page.getAttribute("data-date"));
      setView("monthly", qMonth);
      return;
    }
    var initialView = page ? page.getAttribute("data-view") : "";
    if (initialView === "monthly") {
      setView("monthly", page.getAttribute("data-month"));
      return;
    }
    setView("daily");
  }

  document.querySelectorAll("[data-view-btn]").forEach(function (btn) {
    btn.addEventListener("click", function (event) {
      event.preventDefault();
      var view = btn.getAttribute("data-view-btn");
      if (view === "monthly") {
        var month = page.getAttribute("data-month") || monthFromDate(page.getAttribute("data-date"));
        history.replaceState(null, "", "#monthly/" + month);
        setView("monthly", month);
      } else {
        history.replaceState(null, "", window.location.pathname + window.location.search);
        setView("daily");
      }
    });
  });

  var picker = document.querySelector("[data-date-picker]");
  if (picker) {
    picker.addEventListener("change", function () {
      var value = picker.value;
      if (!value) return;
      if (value < picker.min || value > picker.max) return;
      window.location.href = "/" + value + "/";
    });
  }

  var monthPicker = document.querySelector("[data-month-picker]");
  if (monthPicker) {
    monthPicker.addEventListener("change", function () {
      var value = monthPicker.value;
      if (MONTHS.indexOf(value) < 0) return;
      history.replaceState(null, "", "#monthly/" + value);
      setView("monthly", value);
    });
  }

  document.querySelectorAll("[data-month-prev], [data-month-next]").forEach(function (link) {
    link.addEventListener("click", function (event) {
      var href = link.getAttribute("href") || "";
      var match = href.match(/^#monthly\/(2027-(?:0[1-9]|1[0-2]))$/);
      if (!match) return;
      event.preventDefault();
      history.replaceState(null, "", href);
      setView("monthly", match[1]);
    });
  });

  var printBtn = document.querySelector("[data-sheet-print]");
  if (printBtn) {
    printBtn.addEventListener("click", function (event) {
      event.preventDefault();
      window.print();
    });
  }

  function showShareToast() {
    var toast = document.querySelector("[data-share-toast]");
    if (!toast) return;
    toast.classList.add("is-visible");
    window.setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 1800);
  }

  function copyPageLink() {
    var url = window.location.href;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(url).then(showShareToast);
    }
    return new Promise(function (resolve, reject) {
      var input = document.createElement("input");
      input.value = url;
      document.body.appendChild(input);
      input.select();
      try {
        document.execCommand("copy");
        showShareToast();
        resolve();
      } catch (err) {
        reject(err);
      } finally {
        document.body.removeChild(input);
      }
    });
  }

  var shareBtn = document.querySelector("[data-sheet-share]");
  if (shareBtn) {
    shareBtn.addEventListener("click", function (event) {
      event.preventDefault();
      var title = document.title || "நாள்மணி";
      var url = window.location.href;
      if (navigator.share) {
        navigator.share({ title: title, url: url }).catch(function () {
          copyPageLink();
        });
      } else {
        copyPageLink();
      }
    });
  }

  document.querySelectorAll("[data-dir-filter]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var kind = btn.getAttribute("data-dir-filter") || "all";
      document.querySelectorAll("[data-dir-filter]").forEach(function (other) {
        other.classList.toggle("is-active", other === btn);
      });
      document.querySelectorAll(".dir-entry").forEach(function (entry) {
        var entryKind = entry.getAttribute("data-kind") || "";
        var show = kind === "all" || entryKind === kind;
        entry.classList.toggle("is-hidden", !show);
      });
    });
  });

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
    if (focusInField() || !page) return;
    var view = page.getAttribute("data-view");
    if (event.key === "ArrowLeft") {
      if (view === "monthly") navTo("[data-month-prev]");
      else navTo("[data-nav-prev]");
    }
    if (event.key === "ArrowRight") {
      if (view === "monthly") navTo("[data-month-next]");
      else navTo("[data-nav-next]");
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
      if (touchStartX === null || touchStartY === null || focusInField() || !page) return;
      if (!event.changedTouches || !event.changedTouches.length) return;
      var dx = event.changedTouches[0].clientX - touchStartX;
      var dy = event.changedTouches[0].clientY - touchStartY;
      touchStartX = null;
      touchStartY = null;
      if (Math.abs(dx) < 56 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
      var view = page.getAttribute("data-view");
      if (dx > 0) {
        if (view === "monthly") navTo("[data-month-prev]");
        else navTo("[data-nav-prev]");
      } else {
        if (view === "monthly") navTo("[data-month-next]");
        else navTo("[data-nav-next]");
      }
    },
    { passive: true }
  );

  window.addEventListener("hashchange", applyLocation);
  applyLocation();
})();
