# Clarify

**Tagline:** See what you're really arguing about.

Clarify is a lightweight MVP web app for structured disagreement. It turns free-form discussion into a navigable argument map with AI-style draft structuring, claim-level replies, and context-sensitive coaching.

## What this MVP includes

- Three-pane layout (Conversation, Argument Map, AI + Inspector)
- Modes: Understand / Decide / Resolve
- Brain-dump input and AI draft map generation
- Core node types:
  - issue
  - position
  - claim/reason
  - objection
  - evidence-like reason extraction
  - definition
  - emotion
  - open question
- Claim-level replies attached to exact node IDs
- Unresolved/disputed status handling
- AI coaching suggestions (soft guidance, no verdicts)
- JSON summary export

## Run locally

```bash
python3 -m http.server 4173
```

Open: http://localhost:4173

## Product behavior principles baked into this build

- **Progressive structure:** users start with natural language; structure is suggested.
- **Human-in-the-loop:** generated structure is inspectable and editable in-place.
- **No AI referee:** coaching is advisory and dismissible.
- **Emotional layer:** emotions are first-class nodes; resolve mode nudges acknowledgment.
- **Shared state:** unresolved points remain visible as persistent objects.

## Files

- `index.html`: shell, panes, and controls
- `styles.css`: semantic visual grammar and responsive layout
- `app.js`: map extraction heuristics, interaction model, and state rendering
