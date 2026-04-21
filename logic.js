export const DEFAULT_SETTINGS = {
  focusMinutes: 25,
  shortBreakMinutes: 5,
  longBreakMinutes: 20,
  sessionsBeforeLongBreak: 4,
  soundEnabled: true,
  notificationsEnabled: false,
  tone: "sine",
  theme: "dark",
};

export function uid() {
  return Math.random().toString(36).slice(2, 10);
}

export function minutesToMs(minutes) {
  return minutes * 60 * 1000;
}

export function createTask(payload) {
  return {
    id: uid(),
    title: payload.title,
    notes: payload.notes || "",
    tag: payload.tag || "general",
    priority: payload.priority || "medium",
    dueDate: payload.dueDate || null,
    estimatePomodoros: Number(payload.estimatePomodoros || 0),
    estimateDeepMinutes: Number(payload.estimateDeepMinutes || 0),
    completedPomodoros: 0,
    completedDeepMinutes: 0,
    done: false,
    createdAt: new Date().toISOString(),
  };
}

export function createHabit({ title, frequency }) {
  return {
    id: uid(),
    title,
    frequency,
    checks: {},
    createdAt: new Date().toISOString(),
  };
}

export function createRuntime(settings) {
  return {
    mode: "pomodoro",
    phase: "focus",
    status: "idle",
    startAt: null,
    endAt: null,
    pauseStartedAt: null,
    pausedTotalMs: 0,
    selectedTaskId: null,
    chainId: null,
    completedFocusInChain: 0,
    durationMs: minutesToMs(settings.focusMinutes),
  };
}

export function nextPomodoroPhase(completedFocusInChain, settings) {
  const nextFocusCount = completedFocusInChain + 1;
  const longBreak = nextFocusCount % settings.sessionsBeforeLongBreak === 0;
  return {
    afterFocusPhase: longBreak ? "long-break" : "short-break",
    breakDurationMs: minutesToMs(longBreak ? settings.longBreakMinutes : settings.shortBreakMinutes),
  };
}

export function reconcileRuntime(runtime, now = Date.now()) {
  if (!runtime.endAt || runtime.status !== "running") return runtime;
  const end = new Date(runtime.endAt).getTime();
  if (end > now) return runtime;
  return { ...runtime, status: "expired" };
}

export function createSession({ type, status, startAt, endAt, taskId, chainId, notes = "" }) {
  const startMs = new Date(startAt).getTime();
  const endMs = new Date(endAt).getTime();
  return {
    id: uid(),
    type,
    status,
    taskId: taskId || null,
    chainId: chainId || null,
    notes,
    startAt,
    endAt,
    actualDurationMs: Math.max(0, endMs - startMs),
    createdAt: new Date().toISOString(),
  };
}

export function applySessionToTask(task, session) {
  if (!task || session.status !== "completed") return task;
  const clone = { ...task };
  if (session.type === "focus") clone.completedPomodoros += 1;
  if (session.type === "deep-work") clone.completedDeepMinutes += Math.round(session.actualDurationMs / 60000);
  return clone;
}

export function buildCalendarEvents(tasks, sessions, habits) {
  const taskEvents = tasks
    .filter((t) => t.dueDate)
    .map((t) => ({
      id: `task-${t.id}`,
      type: "planned-task",
      title: `Due: ${t.title}`,
      startAt: `${t.dueDate}T09:00:00.000Z`,
      endAt: `${t.dueDate}T09:30:00.000Z`,
      status: t.done ? "done" : "open",
    }));

  const sessionEvents = sessions.map((s) => ({
    id: `session-${s.id}`,
    type: s.type,
    title: s.type.replace("-", " "),
    startAt: s.startAt,
    endAt: s.endAt,
    status: s.status,
    taskId: s.taskId,
  }));

  const habitEvents = [];
  habits.forEach((h) => {
    Object.entries(h.checks).forEach(([date, complete]) => {
      if (!complete) return;
      habitEvents.push({
        id: `habit-${h.id}-${date}`,
        type: "habit",
        title: `Habit: ${h.title}`,
        startAt: `${date}T07:00:00.000Z`,
        endAt: `${date}T07:20:00.000Z`,
        status: "completed",
      });
    });
  });

  return [...taskEvents, ...sessionEvents, ...habitEvents].sort((a, b) => a.startAt.localeCompare(b.startAt));
}

export function formatDuration(ms) {
  const total = Math.max(0, Math.floor(ms / 1000));
  const m = Math.floor(total / 60);
  const s = total % 60;
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

export function statsForDate(sessions, isoDate) {
  const daySessions = sessions.filter((s) => s.startAt.startsWith(isoDate));
  const completedFocus = daySessions.filter((s) => s.type === "focus" && s.status === "completed").length;
  const deepMinutes = daySessions
    .filter((s) => s.type === "deep-work" && s.status === "completed")
    .reduce((sum, s) => sum + Math.round(s.actualDurationMs / 60000), 0);
  return { completedFocus, deepMinutes, totalSessions: daySessions.length };
}
