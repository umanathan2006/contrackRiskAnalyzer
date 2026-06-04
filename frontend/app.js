/**
 * LexAI — AI Legal Document Analyzer
 * Frontend JS: handles tab switching, file upload, API calls, result rendering
 */

const API_BASE = "https://contrackriskanalyzer.onrender.com";

let currentTab = "file";
let selectedFile = null;

// ── Tab Switching ────────────────────────────────────────────
function switchTab(tab) {
  currentTab = tab;
  document.getElementById("tabFile").classList.toggle("active", tab === "file");
  document.getElementById("tabText").classList.toggle("active", tab === "text");
  document.getElementById("filePanel").classList.toggle("active", tab === "file");
  document.getElementById("textPanel").classList.toggle("active", tab === "text");
  hideError();
}

// ── Drag & Drop ──────────────────────────────────────────────
const dropZone = document.getElementById("dropZone");
const fileInput = document.getElementById("fileInput");

dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("drag-over");
});
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("drag-over"));
dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("drag-over");
  const file = e.dataTransfer.files[0];
  if (file) handleFileSelect(file);
});

fileInput.addEventListener("change", (e) => {
  if (e.target.files[0]) handleFileSelect(e.target.files[0]);
});

function handleFileSelect(file) {
  const allowed = [".pdf", ".txt", ".docx"];
  const ext = "." + file.name.split(".").pop().toLowerCase();
  if (!allowed.includes(ext)) {
    showError("Unsupported file type. Please upload PDF, DOCX, or TXT.");
    return;
  }
  selectedFile = file;
  const el = document.getElementById("selectedFile");
  document.getElementById("selectedFileName").textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
  el.style.display = "flex";
  hideError();
}

// ── Error Handling ───────────────────────────────────────────
function showError(msg) {
  const card = document.getElementById("errorCard");
  document.getElementById("errorMessage").textContent = msg;
  card.classList.add("active");
}
function hideError() {
  document.getElementById("errorCard").classList.remove("active");
}

// ── Loading Steps Animation ──────────────────────────────────
const STEP_DELAYS = [0, 2500, 5500, 8500];

function startLoadingAnimation() {
  const steps = ["step1", "step2", "step3", "step4"];
  steps.forEach((id) => {
    const el = document.getElementById(id);
    el.classList.remove("active", "done");
  });

  steps.forEach((id, i) => {
    setTimeout(() => {
      // Mark previous step done
      if (i > 0) {
        const prev = document.getElementById(steps[i - 1]);
        prev.classList.remove("active");
        prev.classList.add("done");
      }
      document.getElementById(id).classList.add("active");
    }, STEP_DELAYS[i]);
  });
}

function finishLoadingAnimation() {
  ["step1", "step2", "step3", "step4"].forEach((id) => {
    const el = document.getElementById(id);
    el.classList.remove("active");
    el.classList.add("done");
  });
}

// ── Main Analyze Function ────────────────────────────────────
async function analyze() {
  hideError();
  document.getElementById("results").classList.remove("active");

  // Validate input
  if (currentTab === "file" && !selectedFile) {
    showError("Please upload a file first.");
    return;
  }
  if (currentTab === "text") {
    const text = document.getElementById("docText").value.trim();
    if (!text || text.length < 50) {
      showError("Please paste at least 50 characters of document text.");
      return;
    }
  }

  // Show loading
  const btn = document.getElementById("analyzeBtn");
  btn.disabled = true;
  btn.textContent = "⏳ Analyzing...";
  document.getElementById("loadingOverlay").classList.add("active");
  startLoadingAnimation();

  try {
    let data;

    if (currentTab === "file") {
      const formData = new FormData();
      formData.append("file", selectedFile);
      const res = await fetch(`${API_BASE}/analyze/file`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "File analysis failed.");
      }
      data = await res.json();
    } else {
      const text = document.getElementById("docText").value.trim();
      const res = await fetch(`${API_BASE}/analyze/text`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Text analysis failed.");
      }
      data = await res.json();
    }

    finishLoadingAnimation();
    setTimeout(() => {
      document.getElementById("loadingOverlay").classList.remove("active");
      renderResults(data);
    }, 600);

  } catch (err) {
    document.getElementById("loadingOverlay").classList.remove("active");
    showError(err.message || "Connection failed. Make sure the backend is running on port 8000.");
    console.error(err);
  } finally {
    btn.disabled = false;
    btn.textContent = "🔍 Analyze Document with AI Agents";
  }
}

// ── Render Results ───────────────────────────────────────────
function renderResults(data) {
  // Risk score gauge
  const score = data.risk_score || 0;
  const level = (data.risk_level || "MEDIUM").toUpperCase();

  animateGauge(score, level);
  renderRiskCard(score, level);
  renderClauses(data.clauses || []);
  renderRisks(data.risks || []);
  renderExplanation(data);

  document.getElementById("results").classList.add("active");
  setTimeout(() => {
    document.getElementById("results").scrollIntoView({ behavior: "smooth", block: "start" });
  }, 200);
}

function animateGauge(score, level) {
  const colors = {
    LOW: "#10b981", MEDIUM: "#f59e0b", HIGH: "#ef4444", CRITICAL: "#dc2626"
  };
  const fill = document.getElementById("gaugeFill");
  const circumference = 314;
  const offset = circumference - (score / 100) * circumference;

  fill.style.stroke = colors[level] || "#3b82f6";
  fill.style.strokeDashoffset = offset;

  // Animate counter
  const scoreEl = document.getElementById("gaugeScore");
  let current = 0;
  const step = Math.ceil(score / 40);
  const timer = setInterval(() => {
    current = Math.min(current + step, score);
    scoreEl.textContent = current;
    if (current >= score) clearInterval(timer);
  }, 30);
}

function renderRiskCard(score, level) {
  const card = document.getElementById("riskScoreCard");
  card.className = "risk-score-card risk-" + level.toLowerCase();

  const badge = document.getElementById("riskLevelBadge");
  badge.textContent = level + " RISK";
  badge.className = "risk-level-badge badge-" + level.toLowerCase();

  const summaries = {
    LOW: "This contract appears fair and balanced with standard clauses. Minor review recommended.",
    MEDIUM: "This contract has some concerning clauses that warrant careful review before signing.",
    HIGH: "This contract contains multiple high-risk clauses. Seek legal advice before signing.",
    CRITICAL: "⚠️ This contract is heavily one-sided and potentially dangerous. Do NOT sign without legal counsel.",
  };
  document.getElementById("riskSummaryText").textContent = summaries[level] || "";
}

function renderClauses(clauses) {
  document.getElementById("clauseCount").textContent = `${clauses.length} found`;
  const list = document.getElementById("clausesList");
  list.innerHTML = "";

  if (!clauses.length) {
    list.innerHTML = '<p style="font-size:0.82rem;color:var(--text-muted);text-align:center;padding:1rem">No clauses detected.</p>';
    return;
  }

  clauses.forEach((c) => {
    const imp = (c.importance || "MEDIUM").toUpperCase();
    const div = document.createElement("div");
    div.className = `clause-item imp-${imp.toLowerCase()}`;
    div.innerHTML = `
      <div class="clause-top">
        <div class="clause-name">${escHtml(c.title || "Clause")}</div>
        <span class="imp-badge imp-${imp.toLowerCase()}">${imp}</span>
      </div>
      <div class="clause-content">${escHtml(c.content || "")}</div>
    `;
    list.appendChild(div);
  });
}

function renderRisks(risks) {
  document.getElementById("riskCount").textContent = `${risks.length} found`;
  const list = document.getElementById("risksList");
  list.innerHTML = "";

  if (!risks.length) {
    list.innerHTML = '<p style="font-size:0.82rem;color:var(--text-muted);text-align:center;padding:1rem">No risks detected.</p>';
    return;
  }

  risks.forEach((r) => {
    const sev = (r.severity || "MEDIUM").toUpperCase();
    const div = document.createElement("div");
    div.className = `risk-item sev-${sev.toLowerCase()}`;
    div.innerHTML = `
      <div class="risk-top">
        <div class="risk-category">${escHtml(r.category || "Risk")}</div>
        <span class="sev-badge sev-${sev.toLowerCase()}">${sev}</span>
      </div>
      <div class="risk-description">${escHtml(r.description || "")}</div>
    `;
    list.appendChild(div);
  });
}

function renderExplanation(data) {
  document.getElementById("explanationText").textContent =
    data.simplified_explanation || "No explanation generated.";

  const oblList = document.getElementById("obligationList");
  oblList.innerHTML = (data.key_obligations || [])
    .map((o) => `<li>${escHtml(o)}</li>`)
    .join("") || '<li style="color:var(--text-muted)">No obligations listed.</li>';

  const recList = document.getElementById("recommendationList");
  recList.innerHTML = (data.recommendations || [])
    .map((r) => `<li>${escHtml(r)}</li>`)
    .join("") || '<li style="color:var(--text-muted)">No recommendations listed.</li>';

  const ragContent = document.getElementById("ragContent");
  ragContent.textContent = data.rag_context || "No RAG context available.";
}

// ── RAG Toggle ───────────────────────────────────────────────
function toggleRag() {
  const content = document.getElementById("ragContent");
  const toggle = document.getElementById("ragToggle");
  const isOpen = content.classList.toggle("open");
  toggle.textContent = isOpen
    ? "🗄️ Hide RAG Legal Context ▴"
    : "🗄️ View RAG Legal Context Used ▾";
}

// ── Utility ──────────────────────────────────────────────────
function escHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
