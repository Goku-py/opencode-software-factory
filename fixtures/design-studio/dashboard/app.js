/* Northlight Ops dashboard — demo data only, no network calls. */
(function () {
  "use strict";

  function barsFromValues(values, labelFn, visibleLabelFn) {
    return values.map(function (value, i) {
      return {
        value: value,
        ariaLabel: labelFn(i, value),
        shortLabel: visibleLabelFn ? visibleLabelFn(i) : labelFn(i, value)
      };
    });
  }

  var weekdayNames = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  var weekdayFull = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

  var DATASETS = {
    "7d": {
      rangeLabel: "last 7 days",
      axisMax: 150,
      ticks: [0, 50, 100, 150],
      highestWording: function (b) { return b.ariaLabel.split(":")[0] + " was the highest day with " + b.value + " notes created"; },
      highestShort: function (b) { return b.ariaLabel.split(":")[0]; },
      kpis: [
        { label: "Weekly active writers", value: "1,248", deltaText: "+4.2% vs prior 7d", kind: "up", arrow: "▲", directionWord: "increase" },
        { label: "New notebooks", value: "86", deltaText: "+9 vs prior 7d", kind: "up", arrow: "▲", directionWord: "increase" },
        { label: "Notes synced", value: "12,904", deltaText: "+2.1% vs prior 7d", kind: "up", arrow: "▲", directionWord: "increase" },
        { label: "Crash-free sessions", value: "99.8%", deltaText: "−0.1pt vs prior 7d", kind: "down", arrow: "▼", directionWord: "decrease" }
      ],
      bars: barsFromValues(
        [96, 142, 124, 110, 131, 88, 104],
        function (i, v) { return weekdayFull[i] + ": " + v + " notes created"; },
        function (i) { return weekdayNames[i]; }
      )
    },
    "30d": {
      rangeLabel: "last 30 days",
      axisMax: 150,
      ticks: [0, 50, 100, 150],
      highestWording: function (b) { return b.ariaLabel.split(":")[0] + " was the highest day with " + b.value + " notes created"; },
      highestShort: function (b) { return b.ariaLabel.split(":")[0]; },
      kpis: [
        { label: "Weekly active writers", value: "4,912", deltaText: "+6.8% vs prior 30d", kind: "up", arrow: "▲", directionWord: "increase" },
        { label: "New notebooks", value: "342", deltaText: "+38 vs prior 30d", kind: "up", arrow: "▲", directionWord: "increase" },
        { label: "Notes synced", value: "51,730", deltaText: "+5.4% vs prior 30d", kind: "up", arrow: "▲", directionWord: "increase" },
        { label: "Crash-free sessions", value: "99.6%", deltaText: "−0.2pt vs prior 30d", kind: "down", arrow: "▼", directionWord: "decrease" }
      ],
      bars: barsFromValues(
        [88, 102, 115, 98, 124, 131, 109, 96, 118, 142, 127, 105, 99, 121, 136, 112, 94, 119, 128, 108, 101, 133, 146, 117, 103, 126, 139, 111, 97, 122],
        function (i, v) { return "Day " + (i + 1) + ": " + v + " notes created"; },
        function (i) { return (i % 5 === 0 || i === 29) ? String(i + 1) : ""; }
      )
    },
    "90d": {
      rangeLabel: "last 90 days",
      axisMax: 400,
      ticks: [0, 100, 200, 300, 400],
      highestWording: function (b) { return b.ariaLabel.split(":")[0] + " had the highest 3-day total with " + b.value + " notes created"; },
      highestShort: function (b) { return b.ariaLabel.split(":")[0]; },
      kpis: [
        { label: "Weekly active writers", value: "11,384", deltaText: "+12.3% vs prior 90d", kind: "up", arrow: "▲", directionWord: "increase" },
        { label: "New notebooks", value: "1,027", deltaText: "+124 vs prior 90d", kind: "up", arrow: "▲", directionWord: "increase" },
        { label: "Notes synced", value: "148,209", deltaText: "+9.7% vs prior 90d", kind: "up", arrow: "▲", directionWord: "increase" },
        { label: "Crash-free sessions", value: "99.9%", deltaText: "+0.1pt vs prior 90d", kind: "up", arrow: "▲", directionWord: "increase" }
      ],
      bars: barsFromValues(
        [264, 301, 318, 287, 342, 356, 298, 276, 324, 361, 305, 289, 333, 368, 312, 281, 327, 354, 296, 319, 371, 308, 292, 340, 359, 314, 286, 330, 347, 303],
        function (i, v) { return "Days " + (i * 3 + 1) + "–" + (i * 3 + 3) + ": " + v + " notes created"; },
        function (i) { return (i % 5 === 0 || i === 29) ? String(i * 3 + 1) : ""; }
      )
    }
  };

  var currentRange = "7d";
  var currentState = "normal"; // normal | loading | empty | error

  var settingsState = {
    notifications: true,
    digest: true,
    crashReports: false
  };

  var settingsMessages = {
    notifications: {
      on: "Email notifications on.",
      off: "Email notifications off — no alert emails will be sent."
    },
    digest: {
      on: "Weekly digest email on.",
      off: "Weekly digest email off — no digest will be sent."
    },
    crashReports: {
      on: "Crash reports on — only device and app version metadata will be sent.",
      off: "Crash reports off — nothing is sent."
    }
  };

  var els = {};
  [
    "dataRegion", "loadingState", "errorState", "normalContent",
    "kpiStrip", "chartSummary", "chartFigure", "chartYAxis", "chartPlot",
    "chartGridlines", "chartBars", "barLabels", "chartDataBody",
    "chartNormal", "chartEmpty", "tableNormal", "tableEmpty",
    "rangeStatus", "refreshButton", "retryButton", "lastUpdated",
    "settingsStatus", "menuButton", "sidebarNav", "drawerScrim"
  ].forEach(function (id) { els[id] = document.getElementById(id); });

  function formatNumber(n) {
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }

  function totalNotes(ds) {
    return ds.bars.reduce(function (sum, b) { return sum + b.value; }, 0);
  }

  function highestBar(ds) {
    var best = ds.bars[0];
    ds.bars.forEach(function (b) { if (b.value > best.value) { best = b; } });
    return best;
  }

  function renderKpis(ds) {
    els.kpiStrip.textContent = "";
    ds.kpis.forEach(function (kpi) {
      var li = document.createElement("li");

      var label = document.createElement("span");
      label.className = "kpi-label";
      label.textContent = kpi.label;

      var value = document.createElement("span");
      value.className = "kpi-value";
      value.textContent = kpi.value;

      var delta = document.createElement("span");
      delta.className = "kpi-delta delta-" + kpi.kind;
      var arrow = document.createElement("span");
      arrow.className = "delta-arrow";
      arrow.setAttribute("aria-hidden", "true");
      arrow.textContent = kpi.arrow + " ";
      var srDirection = document.createElement("span");
      srDirection.className = "sr-only";
      srDirection.textContent = "(" + kpi.directionWord + ") ";
      delta.appendChild(arrow);
      delta.appendChild(srDirection);
      delta.appendChild(document.createTextNode(kpi.deltaText));

      li.appendChild(label);
      li.appendChild(value);
      li.appendChild(delta);
      els.kpiStrip.appendChild(li);
    });
  }

  function renderEmptyKpis() {
    var labels = ["Weekly active writers", "New notebooks", "Notes synced", "Crash-free sessions"];
    var values = ["0", "0", "0", "—"];
    els.kpiStrip.textContent = "";
    labels.forEach(function (labelText, i) {
      var li = document.createElement("li");
      var label = document.createElement("span");
      label.className = "kpi-label";
      label.textContent = labelText;
      var value = document.createElement("span");
      value.className = "kpi-value";
      value.textContent = values[i];
      var delta = document.createElement("span");
      delta.className = "kpi-delta delta-flat";
      delta.textContent = "no data";
      li.appendChild(label);
      li.appendChild(value);
      li.appendChild(delta);
      els.kpiStrip.appendChild(li);
    });
  }

  function renderChart(ds) {
    var total = totalNotes(ds);
    var best = highestBar(ds);
    var periodWord = currentRange === "90d" ? "3-day periods. " : "";
    var summary = formatNumber(total) + " notes created in the " + ds.rangeLabel + ". " +
      (periodWord ? "Bars show 3-day totals. " : "") +
      ds.highestWording(best) + ".";
    els.chartSummary.textContent = summary;
    els.chartFigure.setAttribute("aria-label", "Bar chart of notes created per day. " + summary);

    // Y axis ticks (top tick first in column-reverse layout: append low -> high)
    els.chartYAxis.textContent = "";
    ds.ticks.forEach(function (tick) {
      var span = document.createElement("span");
      span.textContent = String(tick);
      els.chartYAxis.appendChild(span);
    });

    // Gridlines on rule lines aligned to ticks
    els.chartGridlines.textContent = "";
    ds.ticks.forEach(function (tick) {
      if (tick === 0) { return; }
      var line = document.createElement("span");
      line.className = "gridline";
      line.style.bottom = (tick / ds.axisMax * 100) + "%";
      els.chartGridlines.appendChild(line);
    });

    // Bars
    els.chartBars.textContent = "";
    els.barLabels.textContent = "";
    els.chartDataBody.textContent = "";

    ds.bars.forEach(function (bar) {
      var isMax = bar === best;
      var barEl = document.createElement("div");
      barEl.className = "bar" + (isMax ? " is-max" : "");
      barEl.tabIndex = 0;
      barEl.setAttribute("role", "img");
      barEl.setAttribute("aria-label", bar.ariaLabel + (isMax ? " (highest)" : ""));

      var valueEl = document.createElement("span");
      valueEl.className = "bar-value";
      valueEl.setAttribute("aria-hidden", "true");
      valueEl.textContent = isMax ? (bar.value + " Highest") : String(bar.value);

      var fillEl = document.createElement("span");
      fillEl.className = "bar-fill";
      fillEl.setAttribute("aria-hidden", "true");
      fillEl.style.height = (bar.value / ds.axisMax * 100) + "%";

      barEl.appendChild(valueEl);
      barEl.appendChild(fillEl);
      els.chartBars.appendChild(barEl);

      var labelEl = document.createElement("span");
      labelEl.textContent = bar.shortLabel;
      els.barLabels.appendChild(labelEl);

      var tr = document.createElement("tr");
      var th = document.createElement("th");
      th.scope = "row";
      th.textContent = bar.ariaLabel.split(":")[0] + (isMax ? " (highest)" : "");
      var td = document.createElement("td");
      td.textContent = String(bar.value);
      tr.appendChild(th);
      tr.appendChild(td);
      els.chartDataBody.appendChild(tr);
    });
  }

  function renderRange(rangeKey) {
    currentRange = rangeKey;
    var ds = DATASETS[rangeKey];
    document.querySelectorAll(".segmented-button").forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-range") === rangeKey ? "true" : "false");
    });
    if (currentState === "normal") {
      renderKpis(ds);
      renderChart(ds);
    } else if (currentState === "empty") {
      renderEmptyKpis();
    }
    els.rangeStatus.textContent = "Showing " + ds.rangeLabel + ": " + formatNumber(totalNotes(ds)) + " notes created.";
  }

  function setFixtureState(state) {
    currentState = state;
    document.querySelectorAll(".fixture-button").forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-fixture-state") === state ? "true" : "false");
    });

    els.loadingState.hidden = state !== "loading";
    els.errorState.hidden = state !== "error";
    els.normalContent.hidden = state === "loading" || state === "error";
    els.dataRegion.setAttribute("aria-busy", state === "loading" ? "true" : "false");

    if (state === "normal") {
      els.chartNormal.hidden = false;
      els.chartEmpty.hidden = true;
      els.tableNormal.hidden = false;
      els.tableEmpty.hidden = true;
      renderRange(currentRange);
    } else if (state === "empty") {
      renderEmptyKpis();
      els.chartNormal.hidden = true;
      els.chartEmpty.hidden = false;
      els.tableNormal.hidden = true;
      els.tableEmpty.hidden = false;
    }
    // loading/error: content hidden; skeletons / alert panel shown above.
    // Settings switches are outside the data region, so their state survives.
  }

  // Range segmented control
  document.querySelectorAll(".segmented-button").forEach(function (btn) {
    btn.addEventListener("click", function () {
      renderRange(btn.getAttribute("data-range"));
    });
  });

  // Fixture-state buttons
  document.querySelectorAll(".fixture-button").forEach(function (btn) {
    btn.addEventListener("click", function () {
      setFixtureState(btn.getAttribute("data-fixture-state"));
    });
  });

  // Retry from error -> Normal
  els.retryButton.addEventListener("click", function () {
    setFixtureState("normal");
    var normalBtn = document.querySelector('[data-fixture-state="normal"]');
    if (normalBtn) { normalBtn.focus(); }
  });

  // Refresh: brief busy state, then re-render current dataset
  var refreshing = false;
  els.refreshButton.addEventListener("click", function () {
    if (refreshing || currentState === "loading") { return; }
    if (currentState === "error") { return; }
    refreshing = true;
    els.refreshButton.disabled = true;
    els.refreshButton.textContent = "Refreshing…";
    els.refreshButton.setAttribute("aria-busy", "true");
    els.dataRegion.setAttribute("aria-busy", "true");
    window.setTimeout(function () {
      refreshing = false;
      els.refreshButton.disabled = false;
      els.refreshButton.textContent = "Refresh";
      els.refreshButton.removeAttribute("aria-busy");
      if (currentState === "normal") {
        els.dataRegion.setAttribute("aria-busy", "false");
        renderRange(currentRange);
      } else if (currentState === "empty") {
        els.dataRegion.setAttribute("aria-busy", "false");
      }
      var now = new Date();
      function pad(n) { return (n < 10 ? "0" : "") + n; }
      var months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
      var text = now.getDate() + " " + months[now.getMonth()] + " " + now.getFullYear() + ", " + pad(now.getHours()) + ":" + pad(now.getMinutes());
      els.lastUpdated.textContent = text;
      els.lastUpdated.setAttribute("datetime", now.getFullYear() + "-" + pad(now.getMonth() + 1) + "-" + pad(now.getDate()) + "T" + pad(now.getHours()) + ":" + pad(now.getMinutes()));
    }, 700);
  });

  // Settings switches
  document.querySelectorAll(".switch-control").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var id = btn.id.replace("switch-", "");
      var next = !(btn.getAttribute("aria-checked") === "true");
      settingsState[id] = next;
      btn.setAttribute("aria-checked", next ? "true" : "false");
      var stateEl = document.getElementById("state-" + id);
      if (stateEl) { stateEl.textContent = next ? "On" : "Off"; }
      els.settingsStatus.textContent = settingsMessages[id][next ? "on" : "off"];
    });
  });

  // Mobile drawer
  var drawerOpen = false;
  function openDrawer() {
    drawerOpen = true;
    els.sidebarNav.classList.add("is-open");
    els.drawerScrim.classList.add("is-visible");
    els.menuButton.setAttribute("aria-expanded", "true");
    var firstLink = els.sidebarNav.querySelector(".nav-link");
    if (firstLink) { firstLink.focus(); }
  }
  function closeDrawer(returnFocus) {
    drawerOpen = false;
    els.sidebarNav.classList.remove("is-open");
    els.drawerScrim.classList.remove("is-visible");
    els.menuButton.setAttribute("aria-expanded", "false");
    if (returnFocus) { els.menuButton.focus(); }
  }
  els.menuButton.addEventListener("click", function () {
    if (drawerOpen) { closeDrawer(false); } else { openDrawer(); }
  });
  els.drawerScrim.addEventListener("click", function () { closeDrawer(true); });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && drawerOpen) {
      closeDrawer(true);
    }
  });
  els.sidebarNav.querySelectorAll(".nav-link").forEach(function (link) {
    link.addEventListener("click", function () {
      if (drawerOpen) { closeDrawer(true); }
    });
  });
  if (window.matchMedia) {
    var desktopQuery = window.matchMedia("(min-width: 768px)");
    var onQueryChange = function (e) { if (e.matches && drawerOpen) { closeDrawer(false); } };
    if (desktopQuery.addEventListener) { desktopQuery.addEventListener("change", onQueryChange); }
  }

  // Initial render
  renderRange("7d");
  setFixtureState("normal");
})();
