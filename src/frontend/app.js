const DATA_URL = "../../outputs/reports/dashboard_data.json";
const CHART_URL = "../../outputs/figures/";

const dimensionSelect = document.querySelector("#dimension-select");
const categorySelect = document.querySelector("#category-select");
const comparisonBody = document.querySelector("#comparison-body");
const statusMessage = document.querySelector("#status-message");
const refreshButton = document.querySelector("#refresh-button");

let dashboardData;

const scoreColumns = [
  ["Math", "math score"],
  ["Reading", "reading score"],
  ["Writing", "writing score"],
  ["Overall", "average score"],
];

function formatScore(value) {
  return Number.isFinite(value) ? value.toFixed(1) : "—";
}

function setStatus(message, state) {
  statusMessage.textContent = message;
  statusMessage.dataset.state = state;
}

function makeElement(tagName, className, text) {
  const element = document.createElement(tagName);
  if (className) {
    element.className = className;
  }
  if (text !== undefined) {
    element.textContent = text;
  }
  return element;
}

function renderKpis(kpis, recordCount) {
  const grid = document.querySelector("#kpi-grid");
  grid.replaceChildren();

  for (const kpi of kpis) {
    const card = makeElement("article", "kpi-card");
    card.append(
      makeElement("p", "kpi-label", kpi.label),
      makeElement("div", "kpi-value", formatScore(kpi.mean)),
      makeElement(
        "p",
        "kpi-detail",
        `${kpi.validCount} valid of ${recordCount} records`,
      ),
    );
    grid.append(card);
  }
}

function renderCharts(charts) {
  const grid = document.querySelector("#chart-grid");
  grid.replaceChildren();

  for (const chart of charts) {
    const figure = makeElement("figure", "chart-card");
    const caption = makeElement("figcaption", "", chart.title);
    const image = document.createElement("img");
    const fallback = makeElement(
      "div",
      "chart-fallback",
      "Chart image is not available. Run the backend pipeline to regenerate it.",
    );
    image.alt = chart.description;
    image.src = `${CHART_URL}${encodeURIComponent(chart.filename)}`;
    fallback.hidden = true;
    image.addEventListener("error", () => {
      image.hidden = true;
      fallback.hidden = false;
    });
    figure.append(caption, image, fallback);
    grid.append(figure);
  }
}

function renderInsights(insights) {
  const list = document.querySelector("#insight-list");
  list.replaceChildren();
  for (const insight of insights) {
    list.append(makeElement("li", "", insight));
  }
}

function renderCategories() {
  const dimension = dimensionSelect.value;
  const categories = new Set(
    dashboardData.groupComparisons
      .filter((row) => row.dimension === dimension)
      .map((row) => String(row.category)),
  );
  const previousValue = categorySelect.value;
  categorySelect.replaceChildren(
    new Option("All categories", ""),
    ...[...categories]
      .sort((left, right) => left.localeCompare(right))
      .map((category) => new Option(category, category)),
  );
  if (categories.has(previousValue)) {
    categorySelect.value = previousValue;
  }
  categorySelect.disabled = categories.size === 0;
  renderComparisonTable();
}

function renderComparisonTable() {
  const dimension = dimensionSelect.value;
  const selectedCategory = categorySelect.value;
  const rows = dashboardData.groupComparisons.filter(
    (row) =>
      row.dimension === dimension &&
      (!selectedCategory || String(row.category) === selectedCategory),
  );
  comparisonBody.replaceChildren();

  if (rows.length === 0) {
    const row = document.createElement("tr");
    row.append(makeElement("td", "empty-state", "No group results available."));
    row.firstElementChild.colSpan = 6;
    comparisonBody.append(row);
    return;
  }

  for (const result of rows) {
    const row = document.createElement("tr");
    row.append(makeElement("th", "", String(result.category)));
    row.lastElementChild.scope = "row";
    row.append(makeElement("td", "", String(result.student_count)));
    for (const [, column] of scoreColumns) {
      row.append(makeElement("td", "", formatScore(result[`${column} mean`])));
    }
    comparisonBody.append(row);
  }
}

function clearDashboard() {
  dashboardData = undefined;
  document.querySelector("#record-count").textContent = "Data unavailable";
  document.querySelector("#kpi-grid").replaceChildren();
  document.querySelector("#chart-grid").replaceChildren();
  document.querySelector("#insight-list").replaceChildren(
    makeElement("li", "", "Insights are unavailable until analysis data is generated."),
  );
  comparisonBody.replaceChildren();
  const row = document.createElement("tr");
  const cell = makeElement("td", "empty-state", "No analysis data available.");
  cell.colSpan = 6;
  row.append(cell);
  comparisonBody.append(row);
  dimensionSelect.disabled = true;
  categorySelect.disabled = true;
}

async function loadDashboard() {
  refreshButton.disabled = true;
  setStatus("Loading dashboard data...", "loading");

  try {
    const response = await fetch(DATA_URL, { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`Dashboard data request failed (${response.status}).`);
    }
    const data = await response.json();
    if (!Array.isArray(data.kpis) || !Array.isArray(data.groupComparisons)) {
      throw new Error("Dashboard data has an unexpected format.");
    }

    dashboardData = data;
    document.querySelector("#record-count").textContent =
      `${data.recordCount} of 10 records`;
    document.querySelector("#scope-notice").textContent = data.scopeNotice;
    renderKpis(data.kpis, data.recordCount);
    renderCharts(data.charts);
    renderInsights(data.insights);
    dimensionSelect.disabled = false;
    renderCategories();
    setStatus("Dashboard data loaded.", "success");
  } catch (error) {
    clearDashboard();
    setStatus(
      `${error.message} Add the CSV at data/raw/StudentsPerformance.csv, run ` +
        "`python -m src.backend.pipeline` from the project root, then refresh.",
      "error",
    );
  } finally {
    refreshButton.disabled = false;
  }
}

refreshButton.addEventListener("click", loadDashboard);
dimensionSelect.addEventListener("change", renderCategories);
categorySelect.addEventListener("change", renderComparisonTable);
loadDashboard();
