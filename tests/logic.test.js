import test from 'node:test';
import assert from 'node:assert/strict';
import {
  DEFAULT_SETTINGS,
  applySessionToTask,
  buildCalendarEvents,
  createRuntime,
  createSession,
  createTask,
  nextPomodoroPhase,
  reconcileRuntime,
} from '../logic.js';

test('pomodoro transition uses long break rule', () => {
  const settings = { ...DEFAULT_SETTINGS, sessionsBeforeLongBreak: 4, longBreakMinutes: 30, shortBreakMinutes: 5 };
  const short = nextPomodoroPhase(0, settings);
  const long = nextPomodoroPhase(3, settings);
  assert.equal(short.afterFocusPhase, 'short-break');
  assert.equal(long.afterFocusPhase, 'long-break');
  assert.equal(long.breakDurationMs, 30 * 60 * 1000);
});

test('project progress increments on completed focus sessions', () => {
  const task = createTask({ title: 'Test', estimatePomodoros: 4 });
  const session = createSession({
    type: 'focus',
    status: 'completed',
    startAt: '2026-01-01T10:00:00.000Z',
    endAt: '2026-01-01T10:25:00.000Z',
    taskId: task.id,
    chainId: 'x',
  });
  const updated = applySessionToTask(task, session);
  assert.equal(updated.completedPomodoros, 1);
});

test('runtime reconciliation flags expired running timer after refresh', () => {
  const runtime = createRuntime(DEFAULT_SETTINGS);
  runtime.status = 'running';
  runtime.endAt = '2026-01-01T10:00:00.000Z';
  const reconciled = reconcileRuntime(runtime, new Date('2026-01-01T10:01:00.000Z').getTime());
  assert.equal(reconciled.status, 'expired');
});

test('calendar events include planned tasks, sessions, and habits', () => {
  const tasks = [createTask({ title: 'Due thing', dueDate: '2026-04-21' })];
  const sessions = [
    createSession({
      type: 'deep-work',
      status: 'completed',
      startAt: '2026-04-21T08:00:00.000Z',
      endAt: '2026-04-21T09:00:00.000Z',
      taskId: null,
      chainId: null,
    }),
  ];
  const habits = [{ id: 'h1', title: 'Read', checks: { '2026-04-21': true } }];
  const events = buildCalendarEvents(tasks, sessions, habits);
  assert.equal(events.length, 3);
  assert.ok(events.some((e) => e.type === 'planned-task'));
  assert.ok(events.some((e) => e.type === 'deep-work'));
  assert.ok(events.some((e) => e.type === 'habit'));
});
