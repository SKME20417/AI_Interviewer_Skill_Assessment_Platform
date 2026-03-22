---
name: create-interview-session
description: Scaffold a complete interview session flow including WebRTC setup, Socket.IO gateway, question delivery, and answer collection
---

# Create Interview Session Skill

## Goal
Scaffold the components needed for a new interview session type or delivery mode.

## Steps
1. Ask for: session type (live AI, live with human observer, async video), interview domain (technical, behavioral, situational), and configurable parameters needed.
2. Create session lifecycle handler in `services/interview/session_handler.py`:
   - Session creation (validate candidate + job position, generate video room token, initialize Redis state)
   - Session start (activate VAD, begin TTS delivery, emit `session.started` Kafka event)
   - Question delivery loop (fetch next question from bank/generator, deliver via TTS, activate answer window)
   - Answer collection (receive transcription, store `AnswerRecord`, emit `interview.answer.submitted` Kafka event)
   - Session completion (flush Redis state to PostgreSQL, trigger scoring + report Celery chain)
3. Create Socket.IO event handlers in `streaming/interview_gateway.py`:
   - `connect` / `disconnect` with JWT validation on handshake
   - `answer_submitted`, `proctoring_alert`, `session_state_request`, `reconnect_resume`
4. Create Kafka producer calls for: `interview.session.events`, `interview.answer.submitted`, `interview.frame.analysis`.
5. Create Celery task chain in `workers/interview_tasks.py`: score_all_answers | generate_report | notify_recruiter.
6. Define Redis session state schema: `session:{session_id}` → `{current_question_index, answers_submitted[], time_elapsed, proctoring_flags[], status}`.
7. Add integration tests for the full session lifecycle (create → start → submit answers → complete → score triggered).
8. Summarize all components created.

## Quality rules
- All Socket.IO handlers must be stateless — read/write session state from Redis only.
- Authenticate connections on handshake using JWT — reject unauthenticated connections immediately.
- All Kafka events must include: session_id, candidate_id, job_position_id, timestamp, event_type, payload.
- Proctoring and scoring are decoupled from session flow — emit events, never await ML results inline.
- Session recovery on reconnect must restore exact state from Redis — no data loss on disconnect.
- Never expose scoring data or other candidates' data via Socket.IO events.
- Adaptive question selection must use only performance signals, never demographic signals.
