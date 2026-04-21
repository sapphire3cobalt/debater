import {
  DEFAULT_SETTINGS,
  applySessionToTask,
  buildCalendarEvents,
  createHabit,
  createRuntime,
  createSession,
  createTask,
  formatDuration,
  nextPomodoroPhase,
  reconcileRuntime,
  statsForDate,
  minutesToMs,
} from "./logic.js";

const STORAGE_KEY = "focusforge-v1";

const state = loadState();
state.runtime = reconcileRuntime(state.runtime);

const refs = {
  tabs: [...document.querySelectorAll(".tab")],
  panels: [...document.querySelectorAll(".tab-panel")],
  timerDisplay: document.getElementById("timerDisplay"),
  sessionMeta: document.getElementById("sessionMeta"),
  timerMode: document.getElementById("timerMode"),
  taskPicker: document.getElementById("taskPicker"),
  deepPreset: document.getElementById("deepPreset"),
  customDeep: document.getElementById("customDeep"),
  startBtn: document.getElementById("startBtn"),
  pauseBtn: document.getElementById("pauseBtn"),
  resumeBtn: document.getElementById("resumeBtn"),
  skipBtn: document.getElementById("skipBtn"),
  restartBtn: document.getElementById("restartBtn"),
  stopBtn: document.getElementById("stopBtn"),
  todayStats: document.getElementById("todayStats"),
  todayQueue: document.getElementById("todayQueue"),
  taskForm: document.getElementById("taskForm"),
  quickTaskForm: document.getElementById("quickTaskForm"),
  taskList: document.getElementById("taskList"),
  habitForm: document.getElementById("habitForm"),
  habitList: document.getElementById("habitList"),
  sessionList: document.getElementById("sessionList"),
  settingsForm: document.getElementById("settingsForm"),
  calendarGrid: document.getElementById("calendarGrid"),
  calendarView: document.getElementById("calendarView"),
  calendarLabel: document.getElementById("calendarLabel"),
  prevPeriod: document.getElementById("prevPeriod"),
  nextPeriod: document.getElementById("nextPeriod"),
  themeToggle: document.getElementById("themeToggle"),
  eventDialog: document.getElementById("eventDialog"),
  eventTitle: document.getElementById("eventTitle"),
  eventBody: document.getElementById("eventBody"),
  closeDialog: document.getElementById("closeDialog"),
  exportData: document.getElementById("exportData"),
  importData: document.getElementById("importData"),
};

let timerInterval = null;
state.calendarCursor = state.calendarCursor || new Date().toISOString().slice(0, 10);

function loadState() {
  const saved = localStorage.getItem(STORAGE_KEY);
  if (!saved) return seedState();
  try {
    const parsed = JSON.parse(saved);
    return {
      ...seedState(),
      ...parsed,
      settings: { ...DEFAULT_SETTINGS, ...(parsed.settings || {}) },
      runtime: { ...createRuntime({ ...DEFAULT_SETTINGS, ...(parsed.settings || {}) }), ...(parsed.runtime || {}) },
    };
  } catch {
    return seedState();
  }
}

function seedState() {
  const settings = { ...DEFAULT_SETTINGS };
  return {
    settings,
    tasks: [
      createTask({
        title: "Write literature review",
        notes: "Focus chapter 3",
        tag: "study",
        priority: "high",
        dueDate: new Date().toISOString().slice(0, 10),
        estimatePomodoros: 5,
      }),
    ],
    habits: [createHabit({ title: "Plan tomorrow", frequency: "daily" })],
    sessions: [],
    runtime: createRuntime(settings),
    calendarCursor: new Date().toISOString().slice(0, 10),
  };
}

function persist() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  refs.themeToggle.textContent = theme === "dark" ? "☀️" : "🌙";
}

function requestNotificationPermission() {
  if (state.settings.notificationsEnabled && "Notification" in window && Notification.permission === "default") {
    Notification.requestPermission();
  }
}

function tone(type = "sine") {
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  const o = ctx.createOscillator();
  const g = ctx.createGain();
  o.type = type;
  o.connect(g);
  g.connect(ctx.destination);
  o.frequency.setValueAtTime(720, ctx.currentTime);
  g.gain.setValueAtTime(0.001, ctx.currentTime);
  g.gain.exponentialRampToValueAtTime(0.15, ctx.currentTime + 0.02);
  g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.4);
  o.start();
  o.stop(ctx.currentTime + 0.45);
}

function notify(title, body) {
  if (state.settings.soundEnabled) {
    try { tone(state.settings.tone); } catch {}
  }
  if (state.settings.notificationsEnabled && "Notification" in window && Notification.permission === "granted") {
    new Notification(title, { body });
  }
}

function nowIso() {
  return new Date().toISOString();
}

function getRemainingMs() {
  const runtime = state.runtime;
  if (runtime.status === "paused") {
    return Math.max(0, new Date(runtime.endAt).getTime() - new Date(runtime.pauseStartedAt).getTime());
  }
  return Math.max(0, new Date(runtime.endAt).getTime() - Date.now());
}

function beginRuntime(durationMs, phase, mode) {
  const start = Date.now();
  state.runtime.mode = mode;
  state.runtime.phase = phase;
  state.runtime.status = "running";
  state.runtime.startAt = new Date(start).toISOString();
  state.runtime.endAt = new Date(start + durationMs).toISOString();
  state.runtime.pauseStartedAt = null;
  state.runtime.durationMs = durationMs;
  state.runtime.pausedTotalMs = 0;
  if (!state.runtime.chainId) state.runtime.chainId = crypto.randomUUID?.() || String(Math.random());
  persist();
  render();
}

function completeCurrentSession(status = "completed") {
  if (!state.runtime.startAt || !state.runtime.endAt) return;
  const typeMap = { focus: "focus", "short-break": "short-break", "long-break": "long-break", deep: "deep-work" };
  const type = typeMap[state.runtime.phase] || (state.runtime.mode === "deep" ? "deep-work" : "focus");
  const endAt = status === "completed" ? nowIso() : nowIso();
  const session = createSession({
    type,
    status,
    startAt: state.runtime.startAt,
    endAt,
    taskId: state.runtime.selectedTaskId,
    chainId: state.runtime.chainId,
  });
  state.sessions.unshift(session);

  if (state.runtime.selectedTaskId) {
    state.tasks = state.tasks.map((task) => (task.id === state.runtime.selectedTaskId ? applySessionToTask(task, session) : task));
  }

  if (type === "focus" && status === "completed") {
    state.runtime.completedFocusInChain += 1;
  }
  persist();
}

function startTimer() {
  state.runtime.selectedTaskId = refs.taskPicker.value || null;
  const mode = refs.timerMode.value;

  if (mode === "deep") {
    const minutes = refs.deepPreset.value === "custom" ? Number(refs.customDeep.value) : Number(refs.deepPreset.value);
    beginRuntime(minutesToMs(minutes), "deep", "deep");
    return;
  }

  if (state.runtime.phase === "short-break" || state.runtime.phase === "long-break") {
    beginRuntime(state.runtime.durationMs, state.runtime.phase, "pomodoro");
  } else {
    beginRuntime(minutesToMs(state.settings.focusMinutes), "focus", "pomodoro");
  }
}

function pauseTimer() {
  if (state.runtime.status !== "running") return;
  state.runtime.pauseStartedAt = nowIso();
  state.runtime.status = "paused";
  persist();
  render();
}

function resumeTimer() {
  if (state.runtime.status !== "paused") return;
  const pausedFor = Date.now() - new Date(state.runtime.pauseStartedAt).getTime();
  state.runtime.endAt = new Date(new Date(state.runtime.endAt).getTime() + pausedFor).toISOString();
  state.runtime.pausedTotalMs += pausedFor;
  state.runtime.pauseStartedAt = null;
  state.runtime.status = "running";
  persist();
  render();
}

function skipTimer() {
  if (!["running", "paused"].includes(state.runtime.status)) return;
  completeCurrentSession("skipped");
  transitionAfterEnd();
}

function stopTimer() {
  if (!["running", "paused"].includes(state.runtime.status)) return;
  completeCurrentSession("interrupted");
  resetRuntime();
  persist();
  render();
}

function restartTimer() {
  if (!state.runtime.durationMs) return;
  beginRuntime(state.runtime.durationMs, state.runtime.phase, state.runtime.mode);
}

function resetRuntime() {
  state.runtime = createRuntime(state.settings);
}

function transitionAfterEnd() {
  if (state.runtime.mode === "deep") {
    notify("Deep work session complete", "Great sustained focus.");
    resetRuntime();
    persist();
    render();
    return;
  }

  if (state.runtime.phase === "focus") {
    const { afterFocusPhase, breakDurationMs } = nextPomodoroPhase(state.runtime.completedFocusInChain - 1, state.settings);
    notify("Focus session complete", `Starting ${afterFocusPhase.replace("-", " ")}.`);
    beginRuntime(breakDurationMs, afterFocusPhase, "pomodoro");
    return;
  }

  notify("Break finished", "Starting next focus block.");
  beginRuntime(minutesToMs(state.settings.focusMinutes), "focus", "pomodoro");
}

function tick() {
  if (state.runtime.status !== "running") {
    refs.timerDisplay.textContent = formatDuration(getRemainingMs());
    return;
  }

  const remaining = getRemainingMs();
  refs.timerDisplay.textContent = formatDuration(remaining);
  if (remaining <= 0) {
    completeCurrentSession("completed");
    transitionAfterEnd();
  }
}

function renderTasks() {
  const options = ['<option value="">No task linked</option>'];
  refs.taskList.innerHTML = "";
  const sorted = [...state.tasks].sort((a, b) => Number(a.done) - Number(b.done));
  sorted.forEach((task) => {
    options.push(`<option value="${task.id}">${task.title}</option>`);
    const li = document.createElement("li");
    li.innerHTML = `
      <div>
        <strong>${task.done ? "✅" : "⬜"} ${task.title}</strong>
        <div class="muted">${task.tag} • ${task.priority} • due ${task.dueDate || "n/a"}</div>
        <div class="muted">Pomodoros ${task.completedPomodoros}/${task.estimatePomodoros || "-"} • Deep ${task.completedDeepMinutes}/${task.estimateDeepMinutes || "-"} mins</div>
      </div>
      <div class="row">
        <button data-act="focus" data-id="${task.id}">▶ Focus</button>
        <button data-act="deep" data-id="${task.id}">▶ Deep</button>
        <button data-act="done" data-id="${task.id}">Done</button>
      </div>`;
    refs.taskList.appendChild(li);
  });
  refs.taskPicker.innerHTML = options.join("");

  refs.todayQueue.innerHTML = "";
  state.tasks.filter((t) => !t.done).slice(0, 5).forEach((t) => {
    const li = document.createElement("li");
    li.textContent = `${t.title} (${t.priority})`;
    refs.todayQueue.appendChild(li);
  });
}

function renderHabits() {
  const today = new Date().toISOString().slice(0, 10);
  refs.habitList.innerHTML = "";
  state.habits.forEach((habit) => {
    const done = Boolean(habit.checks[today]);
    const li = document.createElement("li");
    li.innerHTML = `<span>${done ? "✅" : "⬜"} ${habit.title} <small class="muted">${habit.frequency}</small></span><button data-id="${habit.id}">Toggle today</button>`;
    refs.habitList.appendChild(li);
  });
}

function renderSessions() {
  refs.sessionList.innerHTML = "";
  state.sessions.slice(0, 100).forEach((session) => {
    const li = document.createElement("li");
    li.innerHTML = `<strong>${session.type}</strong> • ${session.status} • ${new Date(session.startAt).toLocaleString()} (${Math.round(session.actualDurationMs / 60000)}m)`;
    refs.sessionList.appendChild(li);
  });
}

function getRange(view, cursorIso) {
  const cursor = new Date(`${cursorIso}T00:00:00`);
  if (view === "day") return { start: cursor, days: 1, label: cursor.toDateString() };
  if (view === "week") {
    const day = cursor.getDay();
    const start = new Date(cursor);
    start.setDate(cursor.getDate() - day + 1);
    return { start, days: 7, label: `Week of ${start.toDateString()}` };
  }
  const start = new Date(cursor.getFullYear(), cursor.getMonth(), 1);
  const days = new Date(cursor.getFullYear(), cursor.getMonth() + 1, 0).getDate();
  return { start, days, label: start.toLocaleString(undefined, { month: "long", year: "numeric" }) };
}

function renderCalendar() {
  const view = refs.calendarView.value;
  const { start, days, label } = getRange(view, state.calendarCursor);
  refs.calendarLabel.textContent = label;

  const events = buildCalendarEvents(state.tasks, state.sessions, state.habits);
  refs.calendarGrid.innerHTML = "";
  refs.calendarGrid.className = `calendar ${view}`;

  for (let i = 0; i < days; i += 1) {
    const day = new Date(start);
    day.setDate(start.getDate() + i);
    const dateKey = day.toISOString().slice(0, 10);
    const cell = document.createElement("article");
    cell.className = "calendar-cell";
    const dayEvents = events.filter((e) => e.startAt.startsWith(dateKey));
    cell.innerHTML = `<h4>${day.toLocaleDateString(undefined, { weekday: "short", month: "short", day: "numeric" })}</h4>`;
    dayEvents.forEach((ev) => {
      const b = document.createElement("button");
      b.className = `chip ${ev.type}`;
      b.textContent = `${ev.title} (${new Date(ev.startAt).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })})`;
      b.addEventListener("click", () => {
        refs.eventTitle.textContent = ev.title;
        refs.eventBody.textContent = `${ev.type} • ${ev.status || "planned"}\n${new Date(ev.startAt).toLocaleString()} → ${new Date(ev.endAt).toLocaleString()}`;
        refs.eventDialog.showModal();
      });
      cell.appendChild(b);
    });
    refs.calendarGrid.appendChild(cell);
  }
}

function renderStats() {
  const today = new Date().toISOString().slice(0, 10);
  const stats = statsForDate(state.sessions, today);
  refs.todayStats.innerHTML = `
    <div class="stat"><strong>${stats.completedFocus}</strong><span>Focus done</span></div>
    <div class="stat"><strong>${stats.deepMinutes}</strong><span>Deep minutes</span></div>
    <div class="stat"><strong>${stats.totalSessions}</strong><span>Total sessions</span></div>
  `;
}

function renderTimerMeta() {
  refs.sessionMeta.textContent = `${state.runtime.mode} • ${state.runtime.phase} • ${state.runtime.status}`;
  refs.timerDisplay.textContent = formatDuration(getRemainingMs());
  refs.timerMode.value = state.runtime.mode;
}

function renderSettings() {
  Object.entries(state.settings).forEach(([k, v]) => {
    const el = refs.settingsForm.elements[k];
    if (!el) return;
    if (el.type === "checkbox") el.checked = Boolean(v);
    else el.value = v;
  });
}

function render() {
  setTheme(state.settings.theme);
  renderTimerMeta();
  renderStats();
  renderTasks();
  renderHabits();
  renderSessions();
  renderCalendar();
  renderSettings();
}

refs.tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    refs.tabs.forEach((t) => t.classList.toggle("active", t === tab));
    refs.panels.forEach((p) => p.classList.toggle("active", p.id === tab.dataset.tab));
  });
});

refs.startBtn.addEventListener("click", startTimer);
refs.pauseBtn.addEventListener("click", pauseTimer);
refs.resumeBtn.addEventListener("click", resumeTimer);
refs.skipBtn.addEventListener("click", skipTimer);
refs.restartBtn.addEventListener("click", restartTimer);
refs.stopBtn.addEventListener("click", stopTimer);

refs.taskForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  state.tasks.unshift(createTask(Object.fromEntries(form)));
  e.target.reset();
  persist();
  render();
});

refs.quickTaskForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  state.tasks.unshift(createTask(Object.fromEntries(form)));
  e.target.reset();
  persist();
  render();
});

refs.taskList.addEventListener("click", (e) => {
  const btn = e.target.closest("button");
  if (!btn) return;
  const { act, id } = btn.dataset;
  state.runtime.selectedTaskId = id;
  if (act === "done") {
    state.tasks = state.tasks.map((t) => (t.id === id ? { ...t, done: true } : t));
  }
  if (act === "focus") {
    refs.timerMode.value = "pomodoro";
    state.runtime.phase = "focus";
    startTimer();
  }
  if (act === "deep") {
    refs.timerMode.value = "deep";
    startTimer();
  }
  persist();
  render();
});

refs.habitForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  state.habits.unshift(createHabit(Object.fromEntries(form)));
  e.target.reset();
  persist();
  render();
});

refs.habitList.addEventListener("click", (e) => {
  const btn = e.target.closest("button");
  if (!btn) return;
  const today = new Date().toISOString().slice(0, 10);
  state.habits = state.habits.map((h) => (h.id === btn.dataset.id ? { ...h, checks: { ...h.checks, [today]: !h.checks[today] } } : h));
  persist();
  render();
});

refs.settingsForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  Object.entries(Object.fromEntries(form)).forEach(([k, v]) => {
    if (["soundEnabled", "notificationsEnabled"].includes(k)) {
      state.settings[k] = Boolean(refs.settingsForm.elements[k].checked);
    } else if (["focusMinutes", "shortBreakMinutes", "longBreakMinutes", "sessionsBeforeLongBreak"].includes(k)) {
      state.settings[k] = Number(v);
    } else {
      state.settings[k] = v;
    }
  });
  requestNotificationPermission();
  persist();
  render();
});

refs.calendarView.addEventListener("change", renderCalendar);
refs.prevPeriod.addEventListener("click", () => {
  const view = refs.calendarView.value;
  const d = new Date(`${state.calendarCursor}T00:00:00`);
  d.setDate(d.getDate() - (view === "month" ? 30 : view === "week" ? 7 : 1));
  state.calendarCursor = d.toISOString().slice(0, 10);
  persist();
  renderCalendar();
});
refs.nextPeriod.addEventListener("click", () => {
  const view = refs.calendarView.value;
  const d = new Date(`${state.calendarCursor}T00:00:00`);
  d.setDate(d.getDate() + (view === "month" ? 30 : view === "week" ? 7 : 1));
  state.calendarCursor = d.toISOString().slice(0, 10);
  persist();
  renderCalendar();
});

refs.themeToggle.addEventListener("click", () => {
  state.settings.theme = state.settings.theme === "dark" ? "light" : "dark";
  persist();
  render();
});

refs.closeDialog.addEventListener("click", () => refs.eventDialog.close());

refs.exportData.addEventListener("click", () => {
  const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "focusforge-export.json";
  a.click();
  URL.revokeObjectURL(url);
});

refs.importData.addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const data = JSON.parse(await file.text());
  Object.assign(state, data);
  persist();
  render();
});

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("./sw.js").catch(() => {});
}

requestNotificationPermission();
render();
timerInterval = setInterval(tick, 1000);
window.addEventListener("beforeunload", persist);
