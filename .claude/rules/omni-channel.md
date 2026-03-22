# Interview Session Rules

Apply these rules when editing interview session management, delivery modes, or multi-modal answer collection.

## Session delivery modes
- Support multiple interview delivery modes: fully automated AI (primary), AI + human observer, async video (candidate records on own schedule).
- Each mode has its own session configuration — share core session lifecycle logic, but keep mode-specific behavior in separate handlers.
- Never hardcode mode-specific behavior in shared session services.
- Support adding new delivery modes without modifying core scoring and reporting logic.

## Answer modality
- Primary modality: live video + audio via WebRTC.
- Fallback modality: audio-only (poor video connection), text-only (accessibility).
- Async modality: recorded video responses (candidate uploads per question within a time window).
- Normalize all answer inputs into a common `AnswerRecord` schema regardless of modality.
- Track modality per answer — modality is a factor in scoring model selection.

## Session state management
- Store all in-progress session state in Redis (current question index, answers submitted, time elapsed, proctoring flags).
- Session state in Redis is the source of truth during an interview — PostgreSQL is the authoritative store after completion.
- Flush Redis session state to PostgreSQL atomically on session completion.
- Never allow a session to be marked complete if any mandatory question has no answer record.

## Candidate experience
- Send session join instructions via email with: interview link, system requirements, tech check URL, and tips.
- Provide a pre-interview tech check page (camera, microphone, browser compatibility check) — do not start the session if it fails.
- Display clear progress indicators: current question number, total questions, time remaining.
- Support question read-aloud via TTS for accessibility.
- Allow candidates to report technical issues mid-session — flag the session and notify admin without terminating.

## Session recovery
- If a candidate's connection drops mid-interview, hold the session open in Redis for a configurable window (default: 5 minutes).
- On reconnection, resume from the exact state (same question, same time remaining, saved partial answer).
- If the session cannot be recovered, schedule a re-interview automatically per configured policy.
- Log all disconnection events with duration and reconnection outcome.

## Multi-modal result assembly
- Assemble final answer records from: audio transcription, video frame analysis, text input, and metadata.
- All modalities feed into a single `CompositeAnswerRecord` per question before scoring.
- Scoring models receive the composite record — they do not query individual modalities separately.
