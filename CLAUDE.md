# AI Interviewer & Skill Assessment Platform

## Project Overview

A production-grade AI interviewer that conducts live video/audio interviews, evaluates candidate answers in real time, and generates comprehensive skill assessment reports. Designed for hiring platforms, universities, bootcamps, and enterprises.

## Tech Stack

### Backend
- **FastAPI** — async Python API server (primary service layer)
- **PostgreSQL** — primary relational store (candidates, sessions, assessments, reports)
- **Redis** — session state, real-time caching, Celery task broker/result backend
- **Celery** — async ML task queue (transcription, emotion analysis, scoring, reports)
- **Apache Kafka** — interview event streaming (session events, frame analysis events, answer events)
- **Apache Spark Streaming** — real-time stream processing for analytics and live scoring
- **Google BigQuery** — analytics data warehouse (skill gap analytics, cohort analysis, aggregate dashboards)
- **Delta Lake** — ML training data lake (labeled interview data, model retraining)
- **Alembic** — PostgreSQL schema migrations

### ML / AI
- **MediaPipe** — face mesh, pose estimation, gaze tracking, gesture detection
- **OpenCV** — video frame processing, face presence detection, fraud/spoofing detection
- **OpenAI Whisper / Azure Speech Services** — real-time and post-interview STT transcription
- **pyannote.audio / librosa** — speaker diarization, prosody analysis, tone/pitch features
- **SpeechBrain** — speech emotion recognition (SER) from audio
- **HuggingFace Transformers** — answer relevance scoring, NLI-based evaluation, text classification
- **sentence-transformers** — semantic similarity for answer-to-rubric matching
- **spaCy + PyMuPDF** — resume parsing, entity extraction (skills, experience, education)
- **Claude API (claude-sonnet-4-6)** — question generation, answer evaluation, report generation, LLM judge
- **scikit-learn / XGBoost** — candidate skill scoring, gap analysis, ranking models

### Frontend
- **Next.js 14** (App Router, TypeScript strict) — candidate portal, interviewer dashboard, admin panel
- **WebRTC** — peer-to-peer interview video/audio (Daily.co or Agora SDK as media server)
- **Socket.IO** — real-time interview events, live transcription, proctoring alerts
- **shadcn/ui + Tailwind CSS** — UI component library
- **Recharts / Nivo** — skill gap analytics, assessment dashboards

### Infrastructure
- **Docker + Kubernetes** — containerized microservices, horizontal scaling
- **AWS S3** — interview recordings storage (audio + video)
- **AWS CloudFront** — signed URL video delivery
- **Terraform** — infrastructure as code
- **GitHub Actions** — CI/CD pipelines
- **Prometheus + Grafana** — service metrics, ML model monitoring, alerting

## Architecture

```
candidate-portal (Next.js)
    |-- WebRTC (video/audio) --> media-server (Daily.co / Agora)
    |-- Socket.IO --> interview-gateway (FastAPI WebSocket)
    |-- REST --> api-gateway (FastAPI)

api-gateway
    |-- /interviews   --> interview-service
    |-- /assessments  --> assessment-service
    |-- /candidates   --> candidate-service
    |-- /reports      --> report-service
    |-- /admin        --> admin-service

interview-service --> Kafka (interview.events)
Kafka --> Spark Streaming --> BigQuery (analytics)
Kafka --> ML workers (Celery):
    |-- frame-analysis-worker   (MediaPipe, OpenCV)
    |-- audio-analysis-worker   (Whisper, SpeechBrain, librosa)
    |-- answer-scoring-worker   (HuggingFace, sentence-transformers, Claude)
    |-- report-generation-worker (Claude)

PostgreSQL: interviews, sessions, questions, answers, scores, candidates, reports
Redis: session state, live metrics cache, task results
S3: recordings/
BigQuery: analytics.*
Delta Lake: training_data.*
```

## Directory Structure

```
/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/               # Config, DB, Redis, Kafka clients
│   │   ├── services/
│   │   │   ├── interview/      # Session management, question flow
│   │   │   ├── assessment/     # Scoring, rubrics, grading
│   │   │   ├── candidate/      # Profile, resume, history
│   │   │   ├── report/         # Report generation
│   │   │   ├── admin/          # Platform config, job positions, question banks
│   │   │   └── auth/           # JWT, RBAC
│   │   ├── ml/
│   │   │   ├── resume_parser/  # spaCy, PyMuPDF pipeline
│   │   │   ├── question_gen/   # Claude-powered generation
│   │   │   ├── answer_scorer/  # Relevance scoring, LLM judge
│   │   │   ├── video_analysis/ # MediaPipe, OpenCV workers
│   │   │   ├── audio_analysis/ # Whisper, SpeechBrain, librosa
│   │   │   └── fraud_detector/ # Face presence, spoofing, multi-face
│   │   ├── streaming/
│   │   │   ├── kafka_producer.py
│   │   │   ├── kafka_consumer.py
│   │   │   └── spark_jobs/
│   │   ├── workers/            # Celery task definitions
│   │   └── schemas/            # Shared Pydantic schemas
│   ├── tests/
│   ├── alembic/
│   └── requirements.txt
├── frontend/
│   ├── app/
│   │   ├── candidate/          # Interview room, resume upload, results
│   │   ├── dashboard/          # Analytics, skill gap reports
│   │   └── admin/              # Platform config, job positions, question banks
│   ├── components/
│   │   ├── interview/          # VideoRoom, TranscriptionPanel, QuestionDisplay
│   │   ├── analytics/          # SkillGapChart, ScoreBreakdown, CohortView
│   │   └── ui/                 # shadcn/ui primitives
│   └── lib/
│       ├── webrtc/             # WebRTC session management
│       ├── socket/             # Socket.IO client hooks
│       └── api/                # REST API client modules
├── infrastructure/
│   ├── terraform/
│   ├── k8s/
│   └── docker/
├── spark_jobs/                 # Spark Streaming job definitions
└── .claude/
    ├── rules/
    └── skills/
```

## Key Roles (RBAC)
- **candidate** — takes interviews, uploads resume, views own results
- **recruiter** — manages job positions, question banks, reviews reports
- **admin** — full platform config, user management, model configuration
- **auditor** — read-only access to all reports and audit logs

## Development Commands

```bash
# Backend
cd backend
uvicorn app.main:app --reload --port 8000
celery -A app.workers worker --loglevel=info
pytest -q

# Frontend
cd frontend
npm run dev
npm run lint
npm run type-check

# Spark jobs
spark-submit spark_jobs/interview_stream_processor.py

# Infrastructure
terraform -chdir=infrastructure/terraform plan
```

## Rules Reference
- `.claude/rules/backend-python.md` — FastAPI, async patterns, service/repository layers
- `.claude/rules/frontend-nextjs.md` — Next.js App Router, real-time UI, interview room
- `.claude/rules/interview-engine.md` — AI interviewer conduct, question flow, session logic
- `.claude/rules/ml-pipeline.md` — ML model architecture, inference, versioning
- `.claude/rules/voice-video.md` — WebRTC, transcription, emotion detection, proctoring
- `.claude/rules/nlp-pipeline.md` — Resume parsing, answer scoring, LLM evaluation
- `.claude/rules/realtime-infrastructure.md` — Kafka, Spark, WebSocket, Celery
- `.claude/rules/security.md` — Auth, anti-fraud, proctoring integrity, PII
- `.claude/rules/analytics.md` — BigQuery, skill gap dashboard, cohort analysis
- `.claude/rules/candidate-context.md` — Candidate profile, resume, session history
- `.claude/rules/assessment-workflow.md` — Assessment state machine, scoring, reports
- `.claude/rules/integrations.md` — ATS integrations, video SDK, cloud storage
- `.claude/rules/admin-panel.md` — Platform config, question banks, job positions
