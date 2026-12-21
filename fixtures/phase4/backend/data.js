/*
 * V20 controlled dashboard - shared data and filter module.
 * Contract: docs/contracts/v20-dashboard.md ("Data contract").
 *
 * Classic (non-module) script: safe to load over file:// with
 * <script src="../backend/data.js"></script>. It only touches the two
 * documented globals; it performs no DOM access, no network access and
 * contains no randomness or time-dependent values.
 */
(function () {
  "use strict";

  window.DASHBOARD_DATA = {
    generatedAt: "2026-12-20",
    currency: "USD",
    kpis: [
      { id: "mrr", label: "Monthly recurring revenue", value: "$58,570", delta: "+4.8%" },
      { id: "active-accounts", label: "Active accounts", value: "6", delta: "+2" },
      { id: "trial-accounts", label: "Trials in progress", value: "3", delta: "+1" },
      { id: "churn-rate", label: "Churn rate", value: "2.4%", delta: "-0.6%" },
      { id: "avg-mrr", label: "Avg MRR per account", value: "$4,184", delta: "+3.1%" }
    ],
    rows: [
      { id: "acct-001", customer: "Northwind Analytics", plan: "Growth", mrr: 2400, status: "Active", region: "North America" },
      { id: "acct-002", customer: "Acme Robotics", plan: "Enterprise", mrr: 8900, status: "Active", region: "EMEA" },
      { id: "acct-003", customer: "Blue Harbor Logistics", plan: "Starter", mrr: 490, status: "Trial", region: "North America" },
      { id: "acct-004", customer: "Cedar Peak Media", plan: "Scale", mrr: 3200, status: "Past due", region: "APAC" },
      { id: "acct-005", customer: "Delta Field Systems", plan: "Growth", mrr: 1850, status: "Churned", region: "EMEA" },
      { id: "acct-006", customer: "Evergreen Health", plan: "Enterprise", mrr: 12400, status: "Active", region: "North America" },
      { id: "acct-007", customer: "Fjordline Travel", plan: "Starter", mrr: 290, status: "Trial", region: "EMEA" },
      { id: "acct-008", customer: "Granite Works", plan: "Scale", mrr: 4100, status: "Active", region: "LATAM" },
      { id: "acct-009", customer: "Helio Energy", plan: "Growth", mrr: 2650, status: "Past due", region: "APAC" },
      { id: "acct-010", customer: "Ironwood Legal", plan: "Starter", mrr: 390, status: "Churned", region: "North America" },
      { id: "acct-011", customer: "Juniper Foods", plan: "Scale", mrr: 3750, status: "Active", region: "EMEA" },
      { id: "acct-012", customer: "Keystone Freight", plan: "Growth", mrr: 2100, status: "Trial", region: "APAC" },
      { id: "acct-013", customer: "Lumen Design Co.", plan: "Enterprise", mrr: 15600, status: "Past due", region: "LATAM" },
      { id: "acct-014", customer: "Maple & Main Retail", plan: "Starter", mrr: 450, status: "Active", region: "North America" }
    ]
  };

  function normalize(value) {
    return value === null || value === undefined ? "" : String(value).trim().toLowerCase();
  }

  function asRows(rows) {
    return Array.isArray(rows) ? rows : [];
  }

  window.DASHBOARD_FILTERS = {
    // Case-insensitive substring match on customer OR region, query trimmed.
    // An empty query returns every row (as a copy).
    byQuery: function (rows, query) {
      var list = asRows(rows);
      var needle = normalize(query);
      if (needle === "") {
        return list.slice();
      }
      return list.filter(function (row) {
        if (!row) {
          return false;
        }
        var customer = normalize(row.customer);
        var region = normalize(row.region);
        return customer.indexOf(needle) !== -1 || region.indexOf(needle) !== -1;
      });
    },

    // Case-insensitive status match; "all" (or an empty status) returns every row.
    byStatus: function (rows, status) {
      var list = asRows(rows);
      var wanted = normalize(status);
      if (wanted === "" || wanted === "all") {
        return list.slice();
      }
      return list.filter(function (row) {
        return !!row && normalize(row.status) === wanted;
      });
    },

    // { count, mrrTotal } for the given rows; mrrTotal is a USD number.
    summarize: function (rows) {
      var list = asRows(rows);
      var mrrTotal = 0;
      for (var i = 0; i < list.length; i += 1) {
        var mrr = Number(list[i] && list[i].mrr);
        if (isFinite(mrr)) {
          mrrTotal += mrr;
        }
      }
      return { count: list.length, mrrTotal: Math.round(mrrTotal * 100) / 100 };
    }
  };
})();
