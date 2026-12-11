// OJTFlow ES6+ Frontend Controller — Async Fetch API, XSS Escaping, Chart.js & Theme Toggle

function getCSRFToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute("content") : "";
}

function escapeHTML(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

function showToast(message, isError = false) {
  const container = document.getElementById("toastContainer");
  if (!container) return;
  const toastEl = document.createElement("div");
  toastEl.className = `toast align-items-center text-bg-${isError ? "danger" : "dark"} border-0 show mb-2 shadow`;
  toastEl.innerHTML = `
    <div class="d-flex">
      <div class="toast-body"><i class="bi ${isError ? "bi-exclamation-circle" : "bi-check-circle-fill text-success"} me-2"></i>${escapeHTML(message)}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
    </div>`;
  container.appendChild(toastEl);
  setTimeout(() => toastEl.remove(), 3500);
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-bs-theme", theme);
  localStorage.setItem("ojt-theme", theme);
  const icon = document.getElementById("themeIcon");
  if (icon) {
    icon.className = theme === "dark" ? "bi bi-sun-fill text-warning" : "bi bi-moon-stars-fill";
  }
}

(function () {
  const saved = localStorage.getItem("ojt-theme") || "dark";
  applyTheme(saved);
})();

let facultyRosterCache = [];

function openOrgDetailsModal(studentId) {
  const s = facultyRosterCache.find((item) => item.id === studentId);
  if (!s) return;
  document.getElementById("orgModalTitle").textContent = s.organization;
  document.getElementById("orgModalTrainee").textContent = `Trainee: ${s.full_name} (${s.student_number})`;
  document.getElementById("orgModalSupervisor").textContent = s.org_supervisor;
  document.getElementById("orgModalAddress").textContent = s.org_address;
  document.getElementById("orgModalIndustry").textContent = s.org_industry;
  const modalEl = document.getElementById("orgDetailsModal");
  if (modalEl && window.bootstrap) {
    new bootstrap.Modal(modalEl).show();
  }
}

document.addEventListener("DOMContentLoaded", () => {
  applyTheme(localStorage.getItem("ojt-theme") || "dark");

  const themeBtn = document.getElementById("themeToggleBtn");
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-bs-theme");
      applyTheme(current === "dark" ? "light" : "dark");
    });
  }

  // Live Shift Timer & Async Clock-In/Out
  const shiftBtn = document.getElementById("shiftToggleBtn");
  const timerEl = document.getElementById("liveShiftTimer");
  let timerInterval = null;
  let shiftStartMs = timerEl && timerEl.dataset.startIso ? Date.parse(timerEl.dataset.startIso) : null;

  function startLiveClock() {
    if (!timerEl || !shiftStartMs) return;
    if (timerInterval) clearInterval(timerInterval);
    timerInterval = setInterval(() => {
      const diff = Math.max(0, Math.floor((Date.now() - shiftStartMs) / 1000));
      const hrs = String(Math.floor(diff / 3600)).padStart(2, "0");
      const mins = String(Math.floor((diff % 3600) / 60)).padStart(2, "0");
      const secs = String(diff % 60).padStart(2, "0");
      timerEl.textContent = `${hrs}:${mins}:${secs}`;
    }, 1000);
  }

  if (shiftStartMs) startLiveClock();

  if (shiftBtn) {
    shiftBtn.addEventListener("click", async () => {
      const res = await fetch("/api/student/shift/toggle/", {
        method: "POST",
        headers: { "X-CSRFToken": getCSRFToken(), "Content-Type": "application/json" },
      });
      const data = await res.json();
      if (res.ok) {
        showToast(data.message);
        const badge = document.getElementById("shiftStatusBadge");
        if (data.state === "CLOCKED_IN") {
          shiftBtn.innerHTML = '<i class="bi bi-stop-circle me-1"></i> Clock Out';
          shiftBtn.classList.replace("btn-brand", "btn-danger");
          if (badge) {
            badge.className = "badge text-bg-success";
            badge.textContent = "On Shift";
          }
          shiftStartMs = Date.now();
          startLiveClock();
        } else {
          shiftBtn.innerHTML = '<i class="bi bi-play-circle me-1"></i> Clock In';
          shiftBtn.classList.replace("btn-danger", "btn-brand");
          if (badge) {
            badge.className = "badge text-bg-secondary";
            badge.textContent = "Off Shift";
          }
          if (timerInterval) clearInterval(timerInterval);
          if (timerEl) timerEl.textContent = "00:00:00";
        }
      } else {
        showToast(data.error || "Unable to toggle shift.", true);
      }
    });
  }

  // Student Daily Log Submission
  const logForm = document.getElementById("dailyLogForm");
  if (logForm) {
    logForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {
        log_date: document.getElementById("logDateInput").value,
        hours_rendered: document.getElementById("logHoursInput").value,
        task_summary: document.getElementById("logSummaryInput").value,
      };
      const res = await fetch("/api/student/logs/", {
        method: "POST",
        headers: { "X-CSRFToken": getCSRFToken(), "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (res.ok) {
        const tbody = document.getElementById("dailyLogsTbody");
        const emptyRow = document.getElementById("emptyLogsRow");
        if (emptyRow) emptyRow.remove();

        const tr = document.createElement("tr");
        tr.id = `log-row-${data.id}`;
        tr.innerHTML = `
          <td class="text-nowrap fw-medium">${escapeHTML(data.log_date)}</td>
          <td>${renderExpandableTaskHTML(data.task_summary)}</td>
          <td class="fw-semibold text-nowrap">
            <div class="d-inline-flex align-items-center gap-1">
              <span>${Number(data.hours_rendered).toFixed(2)} hrs</span>
              <button type="button" class="btn btn-sm btn-outline-secondary border-0 rounded-circle px-1 py-0"
                onclick="openTimeDetailsModal(this)"
                data-student="${escapeHTML(data.student_name)}"
                data-date="${escapeHTML(data.log_date)}"
                data-hours="${Number(data.hours_rendered).toFixed(2)}"
                data-time-in="${escapeHTML(data.time_in)}"
                data-time-out="${escapeHTML(data.time_out)}"
                data-break-time="${escapeHTML(data.break_time)}"
                data-source="${escapeHTML(data.time_source)}"
                data-status="${escapeHTML(data.status)}"
                title="View Time In & Time Out">
                <i class="bi bi-three-dots-vertical"></i>
              </button>
            </div>
          </td>
          <td><span class="badge rounded-pill text-bg-warning">PENDING</span></td>
          <td class="text-end"><button class="btn btn-sm btn-outline-danger" onclick="deleteDailyLog(${data.id})"><i class="bi bi-trash"></i></button></td>
        `;
        tbody.prepend(tr);
        document.getElementById("logSummaryInput").value = "";
        const modalEl = document.getElementById("addLogModal");
        if (modalEl && window.bootstrap) bootstrap.Modal.getInstance(modalEl)?.hide();
        showToast("Daily task log submitted.");
      } else {
        showToast(data.error || "Validation error.", true);
      }
    });
  }

  const logSearch = document.getElementById("logSearchInput");
  if (logSearch) {
    logSearch.addEventListener("input", () => {
      const q = logSearch.value.toLowerCase();
      document.querySelectorAll("#dailyLogsTbody tr").forEach((row) => {
        row.style.display = row.textContent.toLowerCase().includes(q) ? "" : "none";
      });
    });
  }

  const pdfForm = document.getElementById("weeklyPdfForm");
  if (pdfForm) {
    pdfForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const formData = new FormData(pdfForm);
      const res = await fetch("/api/student/reports/upload/", {
        method: "POST",
        headers: { "X-CSRFToken": getCSRFToken() },
        body: formData,
      });
      const data = await res.json();
      if (res.ok) {
        showToast(`Week ${data.week_number} report uploaded (${data.size_kb} KB).`);
        setTimeout(() => location.reload(), 700);
      } else {
        showToast(data.error || "PDF upload rejected.", true);
      }
    });
  }

  const studentChartCanvas = document.getElementById("studentHoursChart");
  if (studentChartCanvas && window.Chart) {
    fetch("/api/student/chart/")
      .then((r) => r.json())
      .then((data) => {
        new Chart(studentChartCanvas, {
          type: "bar",
          data: {
            labels: data.labels.length ? data.labels : ["No Logs Yet"],
            datasets: [
              { label: "Approved", data: data.approved.length ? data.approved : [0], backgroundColor: "#10b981", borderRadius: 6 },
              { label: "Pending", data: data.pending.length ? data.pending : [0], backgroundColor: "#f59e0b", borderRadius: 6 },
            ],
          },
          options: {
            responsive: true,
            plugins: { legend: { position: "bottom" } },
            scales: { x: { stacked: true, grid: { display: false } }, y: { stacked: true, beginAtZero: true } },
          },
        });
      });
  }

  // Faculty Cohort Roster AJAX & Risk Chart with 3-Dots Host Organization Details
  const facultyTableBody = document.getElementById("facultyStudentsTbody");
  if (facultyTableBody) {
    let activeRisk = "ALL";
    let facultyChart = null;

    async function loadFacultyRoster() {
      const q = document.getElementById("studentSearchInput")?.value || "";
      const res = await fetch(`/api/faculty/students/?risk=${encodeURIComponent(activeRisk)}&q=${encodeURIComponent(q)}`);
      const data = await res.json();
      facultyRosterCache = data.students;

      if (!data.students.length) {
        facultyTableBody.innerHTML = '<tr><td colspan="5" class="text-center text-muted py-4">No trainees match the selected filter.</td></tr>';
      } else {
        facultyTableBody.innerHTML = data.students
          .map((s) => {
            const badgeClass = s.risk_status === "ON_TRACK" ? "success" : s.risk_status === "NEEDS_ATTENTION" ? "warning" : "danger";
            const label = s.risk_status.replace("_", " ");
            return `
            <tr>
              <td>
                <div class="d-flex align-items-center gap-2">
                  <div class="avatar-circle">${escapeHTML(s.full_name.slice(0, 2).toUpperCase())}</div>
                  <div>
                    <div class="fw-semibold">${escapeHTML(s.full_name)}</div>
                    <div class="small text-muted">${escapeHTML(s.student_number)}</div>
                  </div>
                </div>
              </td>
              <td>
                <div class="d-flex align-items-center justify-content-between gap-2">
                  <span>${escapeHTML(s.organization)}</span>
                  <button type="button" class="btn btn-sm btn-outline-secondary border-0 rounded-circle px-2" onclick="openOrgDetailsModal(${s.id})" title="View supervisor & location details">
                    <i class="bi bi-three-dots-vertical"></i>
                  </button>
                </div>
              </td>
              <td style="min-width: 165px;">
                <div class="d-flex justify-content-between small mb-1">
                  <span>${s.approved_hours.toFixed(1)} / ${s.target_hours.toFixed(0)} hrs</span>
                  <span class="fw-semibold">${s.completion_pct}%</span>
                </div>
                <div class="progress" style="height: 6px;">
                  <div class="progress-bar bg-${badgeClass}" style="width: ${s.completion_pct}%;"></div>
                </div>
              </td>
              <td><span class="badge rounded-pill text-bg-${badgeClass}">${escapeHTML(label)}</span></td>
              <td class="text-end">
                <a href="/reports/export/pdf/?student_id=${s.id}" class="btn btn-sm btn-outline-secondary" title="Download PDF DTR"><i class="bi bi-file-earmark-pdf"></i></a>
              </td>
            </tr>`;
          })
          .join("");
      }

      const chartEl = document.getElementById("facultyRiskChart");
      if (chartEl && window.Chart) {
        const counts = [data.distribution.ON_TRACK, data.distribution.NEEDS_ATTENTION, data.distribution.AT_RISK];
        if (facultyChart) facultyChart.destroy();
        facultyChart = new Chart(chartEl, {
          type: "doughnut",
          data: {
            labels: ["On Track", "Needs Attention", "At Risk"],
            datasets: [{ data: counts, backgroundColor: ["#10b981", "#f59e0b", "#ef4444"], borderWidth: 0 }],
          },
          options: { responsive: true, cutout: "70%", plugins: { legend: { position: "bottom" } } },
        });
      }
    }

    document.querySelectorAll("[data-risk-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-risk-filter]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        activeRisk = btn.getAttribute("data-risk-filter");
        loadFacultyRoster();
      });
    });

    const searchInputEl = document.getElementById("studentSearchInput");
    if (searchInputEl) {
      let searchDebounce = null;
      searchInputEl.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
          e.preventDefault();
          loadFacultyRoster();
        }
      });
      searchInputEl.addEventListener("input", () => {
        clearTimeout(searchDebounce);
        searchDebounce = setTimeout(loadFacultyRoster, 220);
      });
      searchInputEl.addEventListener("search", loadFacultyRoster);
    }
    loadFacultyRoster();
  }

  const gradeForm = document.getElementById("milestoneGradeForm");
  if (gradeForm) {
    gradeForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {
        student_id: document.getElementById("gradeStudentSelect").value,
        milestone_name: document.getElementById("gradeMilestoneInput").value,
        score: document.getElementById("gradeScoreInput").value,
        feedback: document.getElementById("gradeFeedbackInput").value,
      };
      const res = await fetch("/api/faculty/milestones/", {
        method: "POST",
        headers: { "X-CSRFToken": getCSRFToken(), "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (res.ok) {
        showToast(`Saved ${data.milestone_name} (${data.score}%) for ${data.student_name}.`);
        const modalEl = document.getElementById("gradeMilestoneModal");
        if (modalEl && window.bootstrap) bootstrap.Modal.getInstance(modalEl)?.hide();
        setTimeout(() => location.reload(), 600);
      } else {
        showToast(data.error || "Unable to save evaluation.", true);
      }
    });
  }
});

async function deleteDailyLog(logId) {
  const res = await fetch(`/api/student/logs/${logId}/`, {
    method: "DELETE",
    headers: { "X-CSRFToken": getCSRFToken() },
  });
  if (res.ok) {
    document.getElementById(`log-row-${logId}`)?.remove();
    showToast("Pending log removed.");
  } else {
    showToast("Cannot delete log.", true);
  }
}

async function reviewDailyLog(logId, decision) {
  const res = await fetch(`/api/faculty/logs/${logId}/review/`, {
    method: "POST",
    headers: { "X-CSRFToken": getCSRFToken(), "Content-Type": "application/json" },
    body: JSON.stringify({ decision, remarks: decision === "APPROVED" ? "Verified by Faculty Advisor." : "Please revise details." }),
  });
  if (res.ok) {
    document.getElementById(`pending-log-${logId}`)?.remove();
    showToast(`Log ${decision.toLowerCase()}.`);
    setTimeout(() => location.reload(), 550);
  }
}

function fillDemoLogin(username, password) {
  const u = document.getElementById("loginUsernameInput");
  const p = document.getElementById("loginPasswordInput");
  if (u && p) {
    u.value = username;
    p.value = password;
    showToast(`Filled credentials for ${username}`);
  }
}

// Student Completion Circle Graph (Doughnut with Centered Percentage)
document.addEventListener("DOMContentLoaded", () => {
  const ringCanvas = document.getElementById("studentCompletionRing");
  if (ringCanvas && window.Chart) {
    const approved = parseFloat(ringCanvas.dataset.approved || "0");
    const pending = parseFloat(ringCanvas.dataset.pending || "0");
    const remaining = parseFloat(ringCanvas.dataset.remaining || "0");
    const isDark = document.documentElement.getAttribute("data-bs-theme") === "dark";

    new Chart(ringCanvas, {
      type: "doughnut",
      data: {
        labels: ["Approved Hours", "Pending Review", "Remaining Hours"],
        datasets: [{
          data: [approved, pending, remaining],
          backgroundColor: ["#10b981", "#f59e0b", isDark ? "#334155" : "#e2e8f0"],
          borderWidth: 0,
          hoverOffset: 4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        cutout: "74%",
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => ` ${ctx.label}: ${Number(ctx.raw).toFixed(1)} hrs`
            }
          }
        }
      }
    });
  }
});

// Student Completion Circle Graph (Doughnut with Centered Percentage)
document.addEventListener("DOMContentLoaded", () => {
  const ringCanvas = document.getElementById("studentCompletionRing");
  if (ringCanvas && window.Chart) {
    const approved = parseFloat(ringCanvas.dataset.approved || "0");
    const pending = parseFloat(ringCanvas.dataset.pending || "0");
    const remaining = parseFloat(ringCanvas.dataset.remaining || "0");
    const isDark = document.documentElement.getAttribute("data-bs-theme") === "dark";

    new Chart(ringCanvas, {
      type: "doughnut",
      data: {
        labels: ["Approved Hours", "Pending Review", "Remaining Hours"],
        datasets: [{
          data: [approved, pending, remaining],
          backgroundColor: ["#10b981", "#f59e0b", isDark ? "#334155" : "#e2e8f0"],
          borderWidth: 0,
          hoverOffset: 4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        cutout: "74%",
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => ` ${ctx.label}: ${Number(ctx.raw).toFixed(1)} hrs`
            }
          }
        }
      }
    });
  }
});

function openTimeDetailsModal(btn) {
  document.getElementById("timeModalSubtitle").textContent = `${btn.dataset.student} • ${btn.dataset.date}`;
  document.getElementById("timeModalIn").textContent = btn.dataset.timeIn;
  document.getElementById("timeModalOut").textContent = btn.dataset.timeOut;
  document.getElementById("timeModalBreak").textContent = btn.dataset.breakTime || "12:00 PM – 01:00 PM (1.0 hr)";
  document.getElementById("timeModalHours").textContent = `${Number(btn.dataset.hours).toFixed(2)} hrs (${btn.dataset.status})`;
  document.getElementById("timeModalSource").textContent = btn.dataset.source;
  const modalEl = document.getElementById("timeDetailsModal");
  if (modalEl && window.bootstrap) {
    new bootstrap.Modal(modalEl).show();
  }
}


function renderExpandableTaskHTML(text) {
  const safe = escapeHTML(text);
  if ((text || "").length > 130) {
    return `
      <div class="task-text-wrapper">
        <div class="task-text-body task-summary-clamp">${safe}</div>
        <button type="button" class="btn btn-link btn-sm p-0 text-decoration-none fw-semibold mt-1" onclick="toggleTaskExpand(this)">
          <i class="bi bi-arrows-angle-expand me-1"></i>Read more
        </button>
      </div>`;
  }
  return `<div class="task-text-wrapper"><div class="task-text-body">${safe}</div></div>`;
}

function toggleTaskExpand(btn) {
  const wrapper = btn.closest(".task-text-wrapper");
  const body = wrapper ? wrapper.querySelector(".task-text-body") : null;
  if (!body) return;
  const isClamped = body.classList.contains("task-summary-clamp");
  if (isClamped) {
    body.classList.remove("task-summary-clamp");
    body.classList.add("task-summary-expanded");
    btn.innerHTML = '<i class="bi bi-arrows-angle-contract me-1"></i>Show less';
  } else {
    body.classList.remove("task-summary-expanded");
    body.classList.add("task-summary-clamp");
    btn.innerHTML = '<i class="bi bi-arrows-angle-expand me-1"></i>Read more';
  }
}

// Option 1 Hero Interactive Shift Timer Simulator on Landing Page
document.addEventListener("DOMContentLoaded", () => {
  const demoTimerEl = document.getElementById("heroDemoTimer");
  const demoBtn = document.getElementById("heroDemoShiftBtn");
  const demoBadge = document.getElementById("heroDemoStatusBadge");
  const demoSub = document.getElementById("heroDemoSubtext");
  const ringArc = document.getElementById("heroRingArc");
  const ringPct = document.getElementById("heroRingPct");

  if (!demoTimerEl || !demoBtn) return;

  let running = true;
  let elapsedSeconds = 4 * 3600 + 18 * 60 + 22; // 04:18:22

  function formatSpacedTime(sec) {
    const h = String(Math.floor(sec / 3600)).padStart(2, "0");
    const m = String(Math.floor((sec % 3600) / 60)).padStart(2, "0");
    const s = String(sec % 60).padStart(2, "0");
    return `${h} : ${m} : ${s}`;
  }

  setInterval(() => {
    if (!running) return;
    elapsedSeconds += 1;
    demoTimerEl.textContent = formatSpacedTime(elapsedSeconds);
  }, 1000);

  demoBtn.addEventListener("click", () => {
    running = !running;
    if (running) {
      demoBtn.className = "btn btn-danger btn-sm px-3 py-2 rounded-3 fw-semibold w-100";
      demoBtn.innerHTML = '<i class="bi bi-stop-circle me-1"></i> End Shift Demo';
      demoBadge.className = "badge rounded-pill text-bg-success px-2.5 py-1";
      demoBadge.innerHTML = '<i class="bi bi-record-circle me-1"></i>On Shift';
      demoSub.textContent = "312.0 approved hrs • 174.0 hrs remaining";
      if (ringArc) ringArc.style.strokeDashoffset = "135";
      if (ringPct) ringPct.textContent = "64.2%";
    } else {
      demoBtn.className = "btn btn-brand btn-sm px-3 py-2 rounded-3 fw-semibold w-100";
      demoBtn.innerHTML = '<i class="bi bi-play-circle me-1"></i> Resume Shift Demo';
      demoBadge.className = "badge rounded-pill text-bg-secondary px-2.5 py-1";
      demoBadge.innerHTML = '<i class="bi bi-pause-circle me-1"></i>Shift Logged';
      demoSub.textContent = "316.3 logged hrs • Ready for instructor sign-off";
      if (ringArc) ringArc.style.strokeDashoffset = "131.6";
      if (ringPct) ringPct.textContent = "65.1%";
    }
  });
});

// Scroll-Triggered Staggered Reveal for Landing Page Cards & Sections
document.addEventListener("DOMContentLoaded", () => {
  const revealTargets = document.querySelectorAll(
    "#features .bento-card, #roles .role-showcase-card, #architecture .accordion-item, .cta-banner"
  );
  if (!revealTargets.length) return;

  revealTargets.forEach((el, idx) => {
    el.classList.add("scroll-reveal");
    el.style.transitionDelay = `${(idx % 3) * 90}ms`;
  });

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    revealTargets.forEach((el) => observer.observe(el));
  } else {
    revealTargets.forEach((el) => el.classList.add("is-visible"));
  }
});


