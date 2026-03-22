# Interview Engine Rules

Apply these rules when editing the AI interviewer conduct logic, question flow orchestration, or session management.

## Interview session lifecycle
- Sessions have strict lifecycle states: `scheduled > started > in_progress > completed > scored > reported`.
- All state transitions must be validated server-side — clients cannot force state changes.
- Log every state transition with timestamp, trigger, and actor (system or human override).
- Support session pause and resume (candidate technical issues) — never lose answer progress.
- Auto-complete sessions at max duration with a configurable warning at 5 minutes remaining.

## Question flow orchestration
- Questions are served one at a time — never expose the full question set to the candidate upfront.
- Support configurable question ordering: fixed, randomized, adaptive (difficulty adjusts based on prior answers).
- In adaptive mode, select follow-up questions dynamically based on the previous answer's score signal.
- Never skip mandatory questions (defined per job position) regardless of adaptive logic.
- Track which questions were asked, in what order, and with what time allotted per session.

## AI interviewer conduct
- The AI interviewer communicates via TTS (Azure Neural TTS or ElevenLabs) — keep generated speech natural and professional.
- Never generate leading questions, biased language, or questions touching protected characteristics.
- Support configurable interviewer persona per job position (tone: formal, conversational, technical).
- After each answer, the AI may ask a single follow-up for clarification — never badger or repeat the same question.
- All AI-generated speech scripts must go through bias and quality checks before delivery.

## Answer collection
- Set per-question time limits — display a countdown timer to the candidate.
- Accept answers as: audio (primary), text fallback (accessibility), or both.
- Never modify or truncate a candidate's answer after submission.
- Allow candidates to re-record an answer within the time limit — log all attempts, score only the final submission.
- Emit an `answer.submitted` Kafka event immediately upon submission — do not wait for scoring.

## Scoring triggers
- Trigger async scoring (Celery) immediately after each answer submission — do not wait for session end.
- Trigger final composite scoring and report generation after session completion.
- Never block session flow waiting for ML scoring results.
- If scoring fails for a question, flag it for manual review — do not silently skip.

## Human override
- Recruiters can join a live session in observer mode — clearly indicate observer presence to the candidate.
- Recruiters can manually inject a custom question during the session via admin console.
- Manual question injections are logged separately from the standard question flow.
- Never allow recruiters to view real-time scores during the interview — scores are available only after completion.
