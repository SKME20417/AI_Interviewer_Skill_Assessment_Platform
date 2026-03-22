# Interview Engine Rules

Apply these rules when editing interview session orchestration, question delivery, adaptive logic, or TTS/AI interviewer behavior.

## Core principles
- The AI interviewer must be fair, consistent, and unbiased — all candidates for the same position receive equivalent question difficulty and evaluation criteria.
- Never generate or deliver questions that touch on protected characteristics (age, gender, race, religion, national origin, disability, family status).
- Every interview decision (question selection, follow-up generation, session termination) must be logged and auditable.

## Question delivery
- Deliver one question at a time via TTS — never display the next question before the current one is answered.
- Pause STT/VAD before delivering a question via TTS — avoid self-transcription of interviewer speech.
- After TTS completes, activate the answer recording window — use a brief 1-second buffer before VAD activates.
- Display the question text on screen alongside TTS delivery for accessibility and clarity.
- Never repeat a question verbatim if the candidate asks for clarification — rephrase using a stored alternative phrasing.

## Adaptive interview logic
- Adaptive mode selects the next question based on: previous answer score signal (fast estimate, not final score), skill gaps identified so far, and job position required skill coverage.
- Fast score estimates use a lightweight semantic similarity model (sentence-transformers) — not the full scoring pipeline.
- Ensure all mandatory skills per job position are covered before the session ends — track coverage in session state.
- Cap the number of follow-up questions per topic to 2 — prevent over-probing a single area.
- Never use adaptive logic to make the interview harder based on demographic signals — only performance signals.

## Follow-up question generation
- Generate follow-up questions in real time using Claude after receiving the answer transcription.
- Follow-up questions must be directly relevant to the candidate's answer — probe for elaboration, depth, or missing key points.
- Apply latency budget: follow-up generation must complete within 3 seconds of answer submission.
- Cache follow-up question generation prompts — only the dynamic portion (candidate answer excerpt) changes per call.
- If follow-up generation fails or times out, proceed with the next pre-planned question — never stall the session.

## Interviewer persona
- Maintain a consistent, professional tone throughout the session.
- TTS voice and pacing are configurable per job position (formal vs. conversational).
- Do not express opinions, judgments, or positive/negative feedback on candidate answers during the session.
- Use neutral acknowledgment phrases between questions ("Thank you. Moving on to the next question.").

## Session integrity
- If the candidate is flagged by the proctoring system, the interviewer continues the session without informing the candidate — flags are for recruiter review, not real-time intervention.
- If a candidate requests to stop the interview, honor it immediately and log the termination reason as candidate-initiated.
- If technical issues prevent fair session continuation, the system can suggest rescheduling — never force a session completion under degraded conditions.
