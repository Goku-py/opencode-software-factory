/*
 * Pulse Analytics dashboard controller (V20 controlled dashboard, T3).
 * Contract: docs/contracts/v20-dashboard.md
 * Visual spec: design/v20-dashboard/DESIGN_SPEC.md
 *
 * Consumes ONLY the globals set by ../backend/data.js:
 *   window.DASHBOARD_DATA    - rows, kpis, currency
 *   window.DASHBOARD_FILTERS - byQuery, byStatus, summarize
 * The filter logic is never re-implemented here.
 *
 * Classic script (no modules): file:// safe, no network, no build step.
 */
(function () {
  "use strict";

  var data = window.DASHBOARD_DATA;
  var filters = window.DASHBOARD_FILTERS;

  var searchInput = document.getElementById("account-search");
  var statusSelect = document.getElementById("status-filter");
  var resultCount = document.getElementById("result-count");
  var kpiRow = document.getElementById("kpi-row");
  var accountsSection = document.getElementById("accounts-section");
  var accountsBody = document.getElementById("accounts-body");
  var main = document.querySelector(".app-main");

  var KNOWN_STATUSES = { active: true, trial: true, churned: true, paused: true };

  function make(tag, className, text) {
    var node = document.createElement(tag);
    if (className) {
      node.className = className;
    }
    if (text !== undefined && text !== null) {
      node.textContent = String(text);
    }
    return node;
  }

  function disableControls() {
    if (searchInput) {
      searchInput.disabled = true;
    }
    if (statusSelect) {
      statusSelect.disabled = true;
    }
    if (resultCount) {
      resultCount.textContent = "";
    }
  }

  /* Error state (spec 4.7): panel in place of KPI row + table, controls disabled. */
  function renderError() {
    disableControls();
    if (kpiRow && kpiRow.parentNode) {
      kpiRow.parentNode.removeChild(kpiRow);
    }
    if (accountsSection && accountsSection.parentNode) {
      accountsSection.parentNode.removeChild(accountsSection);
    }
    if (!main) {
      return;
    }
    var panel = make("div", "error-panel");
    panel.setAttribute("role", "alert");
    panel.appendChild(make("p", "error-title", "Dashboard data unavailable"));
    panel.appendChild(
      make(
        "p",
        "error-body",
        "The dashboard data could not be loaded. Check that data.js is present, then reload the page."
      )
    );
    main.appendChild(panel);
  }

  if (!data || !filters) {
    renderError();
    return;
  }

  var allRows = Array.isArray(data.rows) ? data.rows : [];
  var kpis = Array.isArray(data.kpis) ? data.kpis : [];

  function deltaInfo(delta) {
    var text = delta === null || delta === undefined ? "" : String(delta).trim();
    if (text === "") {
      return { text: "0.0%", cls: "is-zero" };
    }
    var normalized = text.replace(/\u2212/g, "-");
    var number = parseFloat(normalized);
    if (isNaN(number) || number === 0) {
      return { text: text, cls: "is-zero" };
    }
    if (number > 0) {
      return {
        text: normalized.charAt(0) === "+" ? text : "+" + text,
        cls: "is-positive"
      };
    }
    return {
      text: normalized.charAt(0) === "-" ? text : "-" + text.replace(/^\+/, ""),
      cls: "is-negative"
    };
  }

  function renderKpis() {
    if (!kpiRow) {
      return;
    }
    kpiRow.textContent = "";
    kpis.forEach(function (kpi) {
      if (!kpi) {
        return;
      }
      var info = deltaInfo(kpi.delta);
      var card = make("article", "kpi-card");
      card.appendChild(make("p", "kpi-label", kpi.label));
      card.appendChild(make("p", "kpi-value", kpi.value));
      card.appendChild(make("p", "kpi-delta " + info.cls, info.text));
      kpiRow.appendChild(card);
    });
  }

  /* Status options: "all" sentinel (static in HTML) plus each status in the rows. */
  function renderStatusOptions() {
    if (!statusSelect) {
      return;
    }
    var seen = {};
    allRows.forEach(function (row) {
      var status =
        row && row.status !== null && row.status !== undefined
          ? String(row.status).trim()
          : "";
      var key = status.toLowerCase();
      if (!status || seen[key]) {
        return;
      }
      seen[key] = true;
      var option = document.createElement("option");
      option.value = status;
      option.textContent = status;
      statusSelect.appendChild(option);
    });
  }

  function statusBadge(status) {
    var text =
      status === null || status === undefined || String(status).trim() === ""
        ? "Unknown"
        : String(status).trim();
    var slug = text
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "");
    var badge = make(
      "span",
      "badge " + (KNOWN_STATUSES[slug] ? "badge-" + slug : "badge-neutral")
    );
    var dot = make("span", "badge-dot");
    dot.setAttribute("aria-hidden", "true");
    badge.appendChild(dot);
    badge.appendChild(document.createTextNode(text));
    return badge;
  }

  function formatMoney(amount, currency) {
    var value = Number(amount);
    if (!isFinite(value)) {
      value = 0;
    }
    var code = currency ? String(currency).toUpperCase() : "USD";
    try {
      return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: code,
        maximumFractionDigits: 0
      }).format(value);
    } catch (err) {
      return code + " " + value.toLocaleString("en-US");
    }
  }

  function renderRows(rows) {
    if (!accountsBody) {
      return;
    }
    accountsBody.textContent = "";
    if (rows.length === 0) {
      /* Empty state (spec 4.6): one row spanning all columns. */
      var emptyRow = document.createElement("tr");
      var emptyCell = make("td", "empty-cell");
      emptyCell.colSpan = 5;
      emptyCell.appendChild(make("p", "empty-title", "No matching accounts"));
      emptyCell.appendChild(
        make("p", "empty-body", "Try a different search term or status filter.")
      );
      emptyRow.appendChild(emptyCell);
      accountsBody.appendChild(emptyRow);
      return;
    }
    rows.forEach(function (row) {
      if (!row) {
        return;
      }
      var tr = make("tr", "account-row");
      tr.appendChild(make("td", "cell-customer", row.customer));
      tr.appendChild(make("td", "cell-plan", row.plan));
      tr.appendChild(make("td", "cell-mrr", formatMoney(row.mrr, data.currency)));
      var statusCell = make("td", "cell-status");
      statusCell.appendChild(statusBadge(row.status));
      tr.appendChild(statusCell);
      tr.appendChild(make("td", "cell-region", row.region));
      accountsBody.appendChild(tr);
    });
  }

  function updateCount(rows) {
    if (!resultCount) {
      return;
    }
    var summary = filters.summarize(rows);
    var count =
      summary && typeof summary.count === "number" ? summary.count : rows.length;
    resultCount.textContent = count + (count === 1 ? " account" : " accounts");
  }

  function applyFilters() {
    var query = searchInput ? searchInput.value : "";
    var status = statusSelect ? statusSelect.value : "all";
    var rows = filters.byQuery(allRows, query);
    rows = filters.byStatus(rows, status);
    renderRows(rows);
    updateCount(rows);
  }

  if (searchInput) {
    searchInput.addEventListener("input", applyFilters);
  }
  if (statusSelect) {
    statusSelect.addEventListener("change", applyFilters);
  }

  renderKpis();
  renderStatusOptions();
  applyFilters();
})();
