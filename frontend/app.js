const authView = document.getElementById("auth-view");
const appView = document.getElementById("app-view");
const loginForm = document.getElementById("login-form");
const registerForm = document.getElementById("register-form");
const queryForm = document.getElementById("query-form");
const uploadForm = document.getElementById("upload-form");
const loginError = document.getElementById("login-error");
const registerError = document.getElementById("register-error");
const authToggleButtons = document.querySelectorAll("[data-auth-target]");
const authPanels = document.querySelectorAll("[data-auth-panel]");
const appError = document.getElementById("error");
const uploadStatus = document.getElementById("upload-status");
const queryInput = document.getElementById("query");
const modeInput = document.getElementById("mode");
const submitButton = document.getElementById("submit-button");
const uploadButton = document.getElementById("upload-button");
const clearButton = document.getElementById("clear-button");
const logoutButton = document.getElementById("logout-button");
const userBadge = document.getElementById("user-badge");
const topStatus = document.getElementById("top-status");
const geminiStatus = document.getElementById("gemini-status");
const mongoStatus = document.getElementById("mongo-status");
const webSearchStatus = document.getElementById("web-search-status");
const reportSection = document.getElementById("report-section");
const emptyState = document.getElementById("empty-state");
const reportMeta = document.getElementById("report-meta");
const reportTitle = document.getElementById("report-title");
const reportQuery = document.getElementById("report-query");
const citationCount = document.getElementById("citation-count");
const traceCount = document.getElementById("trace-count");
const savedCount = document.getElementById("saved-count");
const webCount = document.getElementById("web-count");
const sectionCount = document.getElementById("section-count");
const reportBody = document.getElementById("report-body");
const insightsList = document.getElementById("insights-list");
const citationsList = document.getElementById("citations-list");
const tracesList = document.getElementById("traces-list");
const sectionsPanel = document.getElementById("sections-panel");
const reportsList = document.getElementById("reports-list");
const webResultsList = document.getElementById("web-results-list");
const quickQueryButtons = document.querySelectorAll("[data-query]");
const downloadPdfButton = document.getElementById("download-pdf");
const downloadDocxButton = document.getElementById("download-docx");
const reportStatusBadge = document.getElementById("report-status-badge");
const runIdBadge = document.getElementById("run-id-badge");
const modeBadge = document.getElementById("mode-badge");
const sectionBadge = document.getElementById("section-badge");

let authToken = localStorage.getItem("ma_access_token") || "";
let currentUsername = localStorage.getItem("ma_username") || "";
let currentRunId = "";

authToggleButtons.forEach((button) => {
  button.addEventListener("click", () => showAuthPanel(button.dataset.authTarget));
});

quickQueryButtons.forEach((button) => {
  button.addEventListener("click", () => {
    queryInput.value = button.dataset.query || "";
  });
});

modeInput.addEventListener("change", () => {
  modeBadge.textContent = capitalize(modeInput.value || "detailed");
});

logoutButton.addEventListener("click", () => {
  authToken = "";
  currentUsername = "";
  currentRunId = "";
  localStorage.removeItem("ma_access_token");
  localStorage.removeItem("ma_username");
  appView.hidden = true;
  authView.hidden = false;
  clearOutput();
  reportsList.innerHTML = "";
});

clearButton.addEventListener("click", clearOutput);

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  loginError.textContent = "";
  const payload = {
    username: document.getElementById("login-username").value.trim(),
    password: document.getElementById("login-password").value,
  };
  try {
    const data = await publicRequest("/auth/login", payload);
    setSession(data);
    await bootstrapApp();
  } catch (err) {
    loginError.textContent = err.message || "Login failed";
  }
});

registerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  registerError.textContent = "";
  const payload = {
    username: document.getElementById("register-username").value.trim(),
    password: document.getElementById("register-password").value,
    full_name: document.getElementById("register-full-name").value.trim(),
  };
  try {
    const data = await publicRequest("/auth/register", payload);
    setSession(data);
    await bootstrapApp();
  } catch (err) {
    registerError.textContent = err.message || "Registration failed";
  }
});

queryForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  appError.textContent = "";
  submitButton.disabled = true;
  topStatus.textContent = "Generating research report...";
  reportStatusBadge.textContent = "Running";
  reportStatusBadge.classList.add("connected");
  try {
    const data = await authedRequest("/query", {
      query: queryInput.value.trim(),
      mode: modeInput.value,
    });
    renderReport(data);
    await loadSavedReports();
  } catch (err) {
    appError.textContent = err.message || "Query failed";
    reportStatusBadge.textContent = "Issue";
    reportStatusBadge.classList.remove("connected");
    reportStatusBadge.classList.add("disconnected");
  } finally {
    submitButton.disabled = false;
    topStatus.textContent = "System ready for research runs";
  }
});

uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const fileInput = document.getElementById("paper-file");
  if (!fileInput.files.length) {
    uploadStatus.textContent = "Choose a PDF, TXT, or MD file first.";
    return;
  }
  uploadButton.disabled = true;
  uploadStatus.textContent = "Uploading and indexing document...";
  try {
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
    const response = await fetch("/upload", {
      method: "POST",
      headers: authHeaders(),
      body: formData,
    });
    const data = await parseResponse(response);
    uploadStatus.textContent = `Indexed ${data.filename} with ${data.chunks_indexed} chunks.`;
    fileInput.value = "";
  } catch (err) {
    uploadStatus.textContent = err.message || "Upload failed";
  } finally {
    uploadButton.disabled = false;
  }
});

downloadPdfButton.addEventListener("click", () => downloadReport("pdf"));
downloadDocxButton.addEventListener("click", () => downloadReport("docx"));

function setSession(data) {
  authToken = data.access_token;
  currentUsername = data.username;
  localStorage.setItem("ma_access_token", authToken);
  localStorage.setItem("ma_username", currentUsername);
}

function showAuthPanel(target) {
  authPanels.forEach((panel) => {
    panel.hidden = panel.dataset.authPanel !== target;
  });
  authToggleButtons.forEach((button) => {
    button.classList.toggle("active", button.dataset.authTarget === target);
  });
}

async function bootstrapApp() {
  authView.hidden = true;
  appView.hidden = false;
  userBadge.textContent = currentUsername || "User";
  clearOutput();
  await Promise.all([loadSystemStatus(), loadSavedReports()]);
}

async function loadSystemStatus() {
  const response = await fetch("/health");
  const data = await parseResponse(response);
  const geminiConnected = Boolean(data.gemini_connected && data.gemini_verified);
  geminiStatus.textContent = geminiConnected
    ? `Gemini verified (${data.gemini_model || "model set"})`
    : (data.gemini_message || "Gemini unavailable");
  geminiStatus.classList.toggle("connected", geminiConnected);
  geminiStatus.classList.toggle("disconnected", !geminiConnected);

  const mongoConnected = Boolean(data.mongo_connected);
  mongoStatus.textContent = mongoConnected
    ? `MongoDB connected (${data.mongo_database || "database"})`
    : "MongoDB unavailable";
  mongoStatus.classList.toggle("connected", mongoConnected);
  mongoStatus.classList.toggle("disconnected", !mongoConnected);

  const webEnabled = Boolean(data.web_search_enabled);
  webSearchStatus.textContent = data.web_search_message || "Web search unavailable";
  webSearchStatus.classList.toggle("connected", webEnabled);
  webSearchStatus.classList.toggle("disconnected", !webEnabled);
}

async function loadSavedReports() {
  if (!authToken) {
    return;
  }
  try {
    const data = await authedGet("/reports");
    reportsList.innerHTML = "";
    const items = Array.isArray(data.items) ? data.items : [];
    savedCount.textContent = String(items.length);

    if (!items.length) {
      reportsList.innerHTML = `<li class="history-item"><strong>No saved runs yet</strong><p class="list-empty">Generate a report to create your first saved workspace artifact.</p></li>`;
      return;
    }

    items.forEach((item) => {
      const li = document.createElement("li");
      li.className = "history-item";
      li.dataset.runId = item.run_id || "";
      li.innerHTML = `
        <div class="history-meta">
          <strong>${escapeHtml(item.query)}</strong>
          <span class="mini-badge">${escapeHtml(capitalize(item.mode))}</span>
        </div>
        <time>${new Date(item.created_at).toLocaleString()}</time>
        <p>${escapeHtml(item.verified_report.slice(0, 180))}</p>
      `;
      li.addEventListener("click", () => {
        renderSavedReport(item);
        highlightActiveReport(item.run_id);
      });
      if (item.run_id === currentRunId) {
        li.classList.add("active");
      }
      reportsList.appendChild(li);
    });
  } catch (err) {
    savedCount.textContent = "0";
    reportsList.innerHTML = `<li class="history-item">Unable to load saved reports</li>`;
  }
}

function renderReport(data) {
  currentRunId = data.run_id || "";
  const citations = Array.isArray(data.citations) ? data.citations : [];
  const traces = Array.isArray(data.agent_traces) ? data.agent_traces : [];
  const groundedSections = Array.isArray(data.grounded_sections) ? data.grounded_sections : [];
  const webResults = Array.isArray(data.web_results) ? data.web_results : [];
  const insights = Array.isArray(data.insights) ? data.insights : [];
  reportSection.hidden = false;
  emptyState.hidden = true;
  reportTitle.textContent = extractReportTitle(data.verified_report, data.query);
  reportQuery.textContent = data.query || "Research report";
  reportBody.textContent = data.verified_report || "No report content returned.";
  reportMeta.textContent = `Run ${data.run_id || "unknown"} | ${data.created_at ? new Date(data.created_at).toLocaleString() : "now"} | ${capitalize(data.mode || "detailed")} mode`;
  citationCount.textContent = `${citations.length} citations`;
  traceCount.textContent = `${traces.length} traces`;
  sectionCount.textContent = String(groundedSections.length);
  webCount.textContent = String(webResults.length);
  sectionBadge.textContent = `${groundedSections.length} sections`;
  reportStatusBadge.textContent = "Ready";
  reportStatusBadge.classList.remove("disconnected");
  reportStatusBadge.classList.add("connected");
  runIdBadge.textContent = data.run_id ? `Run ${data.run_id}` : "Run unknown";
  modeBadge.textContent = capitalize(data.mode || "detailed");
  renderSimpleList(insightsList, insights);
  renderSimpleList(citationsList, citations);
  renderTraces(traces);
  renderSections(groundedSections);
  renderWebResults(webResults);
  highlightActiveReport(currentRunId);
}

function clearOutput() {
  appError.textContent = "";
  currentRunId = "";
  reportSection.hidden = true;
  emptyState.hidden = false;
  reportTitle.textContent = "Verified Research Output";
  reportQuery.textContent = "No active query yet";
  reportMeta.textContent = "No report generated yet";
  citationCount.textContent = "0 citations";
  traceCount.textContent = "0 traces";
  sectionCount.textContent = "0";
  webCount.textContent = "0";
  reportStatusBadge.textContent = "Idle";
  reportStatusBadge.classList.remove("connected", "disconnected");
  runIdBadge.textContent = "Run pending";
  modeBadge.textContent = capitalize(modeInput.value || "detailed");
  sectionBadge.textContent = "0 sections";
  reportBody.textContent = "";
  insightsList.innerHTML = "";
  citationsList.innerHTML = "";
  tracesList.innerHTML = "";
  sectionsPanel.innerHTML = "";
  webResultsList.innerHTML = "";
  highlightActiveReport("");
}

function renderSimpleList(target, items) {
  target.innerHTML = "";
  if (!items.length) {
    const li = document.createElement("li");
    li.textContent = "No items to display yet.";
    target.appendChild(li);
    return;
  }
  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    target.appendChild(li);
  });
}

function renderTraces(traces) {
  tracesList.innerHTML = "";
  if (!traces.length) {
    tracesList.innerHTML = `<article class="trace-card"><div class="trace-header"><strong>No agent traces available</strong><span>Saved snapshots may not include detailed pipeline outputs.</span></div><p>Run a fresh query to inspect the current researcher, analyst, writer, reviewer, and fact-checker flow.</p></article>`;
    return;
  }
  traces.forEach((trace) => {
    const item = document.createElement("article");
    item.className = "trace-card";
    item.innerHTML = `<div class="trace-header"><strong>${escapeHtml(trace.agent)}</strong><span>${escapeHtml(trace.summary)}</span></div><p>${escapeHtml(trace.output_preview)}</p>`;
    tracesList.appendChild(item);
  });
}

function renderSections(sections) {
  sectionsPanel.innerHTML = "";
  if (!sections.length) {
    sectionsPanel.innerHTML = `<article class="section-card"><h4>No grounded sections available</h4><p>The active report does not include section-level citation mappings yet. Run a fresh grounded query or inspect the saved report text above.</p><ul class="citation-records"><li>No direct section citation match</li></ul></article>`;
    return;
  }
  sections.forEach((section) => {
    const card = document.createElement("article");
    card.className = "section-card";
    const citations = (section.citations || []).map((item) => `<li><strong>${escapeHtml(item.source)}</strong><span>${escapeHtml(item.excerpt)}</span></li>`).join("");
    card.innerHTML = `<h4>${escapeHtml(section.title)}</h4><p>${escapeHtml(section.content)}</p><ul class="citation-records">${citations || "<li>No direct section citation match</li>"}</ul>`;
    sectionsPanel.appendChild(card);
  });
}

function renderWebResults(results) {
  webResultsList.innerHTML = "";
  results.forEach((item) => {
    const li = document.createElement("li");
    li.innerHTML = item.url ? `<a href="${escapeAttribute(item.url)}" target="_blank" rel="noreferrer">${escapeHtml(item.title || item.source)}</a>` : escapeHtml(item.title || item.source);
    webResultsList.appendChild(li);
  });
  if (!results.length) {
    const li = document.createElement("li");
    li.textContent = "No live web search results were used for this run.";
    webResultsList.appendChild(li);
  }
}

async function downloadReport(format) {
  if (!currentRunId) {
    appError.textContent = "Generate or select a saved report first.";
    return;
  }
  const response = await fetch(`/reports/${currentRunId}/download/${format}`, {
    headers: authHeaders(),
  });
  if (!response.ok) {
    const message = await response.text();
    appError.textContent = message || `Unable to download ${format.toUpperCase()}`;
    return;
  }
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = `${currentRunId}.${format}`;
  anchor.click();
  URL.revokeObjectURL(url);
}

function renderSavedReport(item) {
  currentRunId = item.run_id || "";
  reportSection.hidden = false;
  emptyState.hidden = true;
  reportTitle.textContent = extractReportTitle(item.verified_report, item.query);
  reportQuery.textContent = item.query || "Saved report";
  reportMeta.textContent = `Run ${item.run_id || "unknown"} | ${item.created_at ? new Date(item.created_at).toLocaleString() : "Saved run"} | ${capitalize(item.mode || "detailed")} mode`;
  reportBody.textContent = item.verified_report || "No report content returned.";
  citationCount.textContent = `${(item.citations || []).length} citations`;
  traceCount.textContent = "0 traces";
  sectionCount.textContent = "0";
  webCount.textContent = "0";
  sectionBadge.textContent = "0 sections";
  reportStatusBadge.textContent = "Saved";
  reportStatusBadge.classList.remove("disconnected");
  reportStatusBadge.classList.add("connected");
  runIdBadge.textContent = item.run_id ? `Run ${item.run_id}` : "Run saved";
  modeBadge.textContent = capitalize(item.mode || "detailed");
  renderSimpleList(insightsList, []);
  renderSimpleList(citationsList, Array.isArray(item.citations) ? item.citations : []);
  renderTraces([]);
  renderSections([]);
  renderWebResults([]);
  highlightActiveReport(currentRunId);
}

function highlightActiveReport(runId) {
  Array.from(reportsList.querySelectorAll(".history-item")).forEach((item) => {
    item.classList.toggle("active", item.dataset.runId === runId && Boolean(runId));
  });
}

function extractReportTitle(reportText, query) {
  const lines = String(reportText || "")
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean);
  const titleLine = lines.find((line) => /^title:/i.test(line));
  if (titleLine) {
    return titleLine.replace(/^title:\s*/i, "").trim() || formatQueryTitle(query);
  }
  return formatQueryTitle(query);
}

function formatQueryTitle(query) {
  const normalized = String(query || "").trim();
  if (!normalized) {
    return "Verified Research Output";
  }
  return normalized
    .split(/\s+/)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join(" ");
}

async function publicRequest(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseResponse(response);
}

async function authedRequest(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { ...authHeaders(), "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseResponse(response);
}

async function authedGet(url) {
  const response = await fetch(url, {
    headers: authHeaders(),
  });
  return parseResponse(response);
}

function authHeaders() {
  return authToken ? { Authorization: `Bearer ${authToken}` } : {};
}

async function parseResponse(response) {
  const text = await response.text();
  let data = {};
  try {
    data = text ? JSON.parse(text) : {};
  } catch (_) {
    data = {};
  }
  if (!response.ok) {
    throw new Error(data.detail || text || "Request failed");
  }
  return data;
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function escapeAttribute(value) {
  return String(value).replace(/"/g, "&quot;");
}

function capitalize(value) {
  if (!value) return "";
  return value.charAt(0).toUpperCase() + value.slice(1);
}

if (authToken) {
  bootstrapApp();
} else {
  authView.hidden = false;
  appView.hidden = true;
  showAuthPanel("login");
}
