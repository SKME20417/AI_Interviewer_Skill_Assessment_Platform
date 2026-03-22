# Voice and Video Rules

Apply these rules when editing video interview, audio analysis, transcription, or proctoring features.

## WebRTC interview sessions
- Use WebRTC for peer-to-peer video/audio via Daily.co or Agora as the media server.
- Gracefully degrade video quality on poor connections — audio must remain stable.
- Generate signed access tokens for video room entry — never expose API keys to the client.
- Track connection quality (packet loss, jitter, bitrate) and store per session.
- Set hard limits on interview session duration — auto-close after max time with warning.

## Audio processing
- Use streaming STT (Whisper via websocket or Azure Speech) for real-time transcription — never batch-only during live interviews.
- Apply Voice Activity Detection (VAD) before sending audio to STT — do not waste compute on silence.
- Run prosody analysis (pitch, tempo, energy, pause patterns) asynchronously via Celery after each answer.
- Run SpeechBrain emotion recognition on answer audio segments — store results as structured metadata per answer.
- Store raw audio segments in S3 keyed by `session_id/question_id` — never in the database.
- Generate signed S3 URLs with expiry for authorized playback — never expose public URLs.

## Video / computer vision
- Sample video frames at a configurable rate (default: 1 fps for analysis, not every frame).
- Run MediaPipe face mesh and pose estimation on sampled frames via dedicated Celery workers.
- Never run OpenCV/MediaPipe inference synchronously in the interview gateway — always async via workers.
- Store per-frame analysis results (gaze direction, head pose, expression) as time-series metadata, not inline in the main interview record.

## Proctoring and fraud detection
- Detect and flag: no face detected, multiple faces in frame, face spoofing (static photo/video), gaze consistently away from screen.
- Apply proctoring rules as configurable thresholds per job position — not hardcoded.
- Never auto-terminate an interview solely on proctoring alerts — flag for human review.
- Log every proctoring event with timestamp, frame reference, confidence score, and flag type.
- Proctoring data must be stored separately from performance scores — keep them decoupled.

## Recording and storage
- Store session recordings in S3 under `recordings/{session_id}/` — video and audio as separate files.
- Log session metadata (duration, resolution, connection quality, proctoring summary) — never store raw audio/video in the database.
- Apply configurable retention policies per tenant for recording data.
- Support recording consent acknowledgment before the session begins.

## Performance
- Buffer audio chunks efficiently — avoid excessive memory allocation in the gateway.
- Set hard timeouts on all media processing Celery tasks.
- Monitor transcription latency, emotion analysis latency, and frame processing latency separately.
