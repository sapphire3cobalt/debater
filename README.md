# FocusForge

FocusForge is a production-style, single-user, local-first productivity web app that combines Pomodoro execution, deep work tracking, task/project planning, habits, and in-app calendar review.

## Executive summary

- **No auth, no backend, no cloud requirement.** All data persists in browser localStorage.
- **Timer engine with resilient recovery.** Pomodoro and deep work sessions use real timestamps and survive refresh.
- **Linked work records.** Completed sessions become calendar events and history records.
- **Task + habit planning.** Task estimates (Pomodoro + deep minutes), due dates, priorities, and daily/weekly habits.
- **Calendar visibility.** Day/week/month views render planned + completed productivity records.
- **PWA-ready and offline-capable.** Manifest + service worker included.

## Chosen stack and why

- **Vanilla HTML/CSS/JavaScript (ES modules):** fastest local-first runtime, no build/deploy complexity, high maintainability for single-page app.
- **Node built-in test runner:** zero dependency unit tests for timer/session logic.
- **Web platform APIs:** localStorage, Notifications API, Web Audio API, Service Worker.

## Architecture overview

- `index.html` contains the full app shell with tabbed sections.
- `app.js` handles UI state, event wiring, timer orchestration, rendering, persistence, and PWA registration.
- `logic.js` contains pure domain logic for task/session creation, Pomodoro transitions, recovery, progress accounting, calendar event generation, and stats.
- `sw.js` and `manifest.webmanifest` provide installability and offline cache behavior.

## Folder structure

```text
.
├── app.js
├── index.html
├── logic.js
├── manifest.webmanifest
├── package.json
├── README.md
├── styles.css
├── sw.js
└── tests
    └── logic.test.js
```

## Implemented features

- Pomodoro mode with automatic short/long break transitions and configurable long-break cadence.
- Deep work mode with presets and custom duration.
- Timer actions: start, pause, resume, skip, restart, stop.
- Real execution logging with completed/skipped/interrupted statuses.
- Task/project system with estimate vs actual progress.
- Habit tracker (daily/weekly) with calendar integration.
- Day/week/month calendar of planned tasks, habits, and real sessions.
- Session history timeline.
- Theme switcher (dark/light) with persistence.
- Browser notifications + tone selection + sound toggle.
- Export/import JSON data.
- PWA manifest + offline service worker caching.
- Seed data for immediate demo use.

## Test strategy

`tests/logic.test.js` includes:
- Pomodoro cycle transition checks.
- Long-break rule checks.
- Project progress accounting checks.
- Runtime persistence/recovery checks.
- Calendar event generation sanity checks.

## Run instructions

### Option 1: quick local static server

```bash
python3 -m http.server 4173
```

Open http://localhost:4173

### Option 2: run unit tests

```bash
npm test
```

## UX rationale

- Prioritized frictionless **start-work-now** flow from dashboard.
- Made timer primary and high-contrast for deep focus sessions.
- Kept habits lightweight to avoid overwhelming focus workflow.
- Calendar reflects real behavior (actual timestamps) rather than decorative estimates.
- Organized complex capability into tabbed architecture to reduce cognitive load.

## Assumptions

- Single-user only, one browser profile/device at a time.
- Local time is source of truth for session timestamping.
- Browser notification permissions are optional and user-controlled.
- Built-in generated tone alerts are preferred over bundling audio assets.
