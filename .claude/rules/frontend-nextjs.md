# Frontend Next.js Rules

Apply these rules when editing Next.js and TypeScript files.

## Architecture
- Use Next.js 14 App Router with strict TypeScript — no `any` types.
- Keep presentational and data-fetching concerns separate.
- Avoid oversized pages; split into focused components.
- Reuse shared UI primitives from shadcn/ui instead of duplicating layouts.
- Keep API calls centralized in dedicated client modules under `lib/api/`.

## Interview room UI
- The interview room is the most critical UI — keep it focused and distraction-free.
- Show only: video feed, current question, answer timer, and transcription panel.
- Handle WebRTC connection state explicitly: connecting, connected, degraded, failed.
- Display real-time transcription streamed via Socket.IO — debounce rapid updates.
- Show proctoring alerts (no face detected, multiple faces) as non-blocking banners, never modal dialogs that interrupt the interview flow.
- Never allow the candidate to review or edit previous answers during the session.

## Real-time UI
- Use custom Socket.IO hooks for live transcription, session events, and proctoring alerts.
- Handle reconnection gracefully — resume session state from server on reconnect.
- Show real-time indicators: recording status, transcription status, time remaining.
- Debounce rapid state updates to prevent render thrashing.

## States and UX
- Add loading, empty, and error states for all async UI.
- Show skeleton loaders for dashboard and analytics views.
- The candidate portal must be fully keyboard accessible and screen-reader friendly.
- Handle offline/reconnection gracefully with clear user guidance.

## Analytics dashboard
- Use Recharts or Nivo for skill gap charts, score breakdowns, and cohort comparisons.
- Apply RBAC to dashboard data — candidates see own results, recruiters see all for their positions.
- Support drill-down from summary metrics to individual session records.
- Stream live analytics updates via Socket.IO for recruiter monitoring views.

## Admin panel
- Use role-based rendering — hide controls the user cannot access.
- Add confirmation dialogs for destructive actions (delete question bank, archive position).
- Keep configuration forms validated client-side and server-side.
- Support bulk operations for question bank management.
