# Multi-Language Support Rules

Apply these rules when editing language detection, multilingual interview support, or localized UI features.

## Language detection
- Detect candidate language from resume content and browser locale early — before interview session starts.
- Detect spoken language from STT output during the interview — flag unexpected language switches.
- Use the detected language to route to the appropriate question bank language variant and LLM prompt template.
- Handle code-switching (mixed languages) gracefully in technical interviews — do not penalize for technical terms in English.
- Log detected language with confidence for monitoring and quality review.

## Multilingual interview support
- Question banks must support multiple language variants per question — link via question_id with language_code.
- Generate AI follow-up questions in the same language as the candidate's response.
- Answer scoring must account for language — use language-appropriate semantic similarity models.
- LLM judge prompts must specify the candidate's language explicitly to avoid scoring bias.
- TTS interviewer voice must match the candidate's language — configure per language via admin panel.

## STT and translation
- Configure Azure Speech or Whisper with the correct language/locale before the session starts.
- Support mid-session language confirmation if detection confidence is low.
- Transcriptions are stored in the candidate's spoken language — do not auto-translate transcripts.
- If recruiters need to review transcripts in a different language, offer on-demand translation as a separate step, labeled as AI-translated.
- Preserve technical terms, code snippets, and proper nouns through translation without modification.

## Localization (UI)
- Keep all user-facing strings in localization files (i18n) — never hardcode text in components.
- Support locale-specific formatting (dates, numbers, time zones) in the candidate portal and recruiter dashboard.
- Test AI-generated question quality in all supported interview languages.
- Track language distribution across sessions for capacity planning (STT costs, question bank coverage).
