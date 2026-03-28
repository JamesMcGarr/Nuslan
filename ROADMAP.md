# Nuslan — Development Roadmap

> Implementation plan for the Nuslan relationship-wellness app.

## Overview

Nuslan is a cross-platform mobile app (React Native / Expo) with a Python/FastAPI backend, deployed on Firebase/Google Cloud (Ireland region). The MVP delivers social login, user profiles with photos, and an AI chat companion. The architecture is designed for future multi-region support, swappable AI providers, and database migration.

### Architecture

```
nuslan/
├── apps/
│   └── mobile/          # React Native (Expo) — iOS + Android
├── services/
│   └── api/             # Python / FastAPI backend
├── packages/
│   └── shared/          # Shared types, constants, API contracts (TypeScript)
├── infra/               # Terraform IaC for GCP + Firebase
├── .github/             # CI/CD workflows
└── pnpm-workspace.yaml  # pnpm monorepo config
```

---

## Phase 1: Project Scaffolding & CI/CD — ✅ Complete

**Goal:** End-to-end pipeline from code push to deployed backend + mobile builds.

- Mono-repo structure with Turborepo + pnpm workspaces
- React Native (Expo) mobile app skeleton
- FastAPI backend with health check endpoint
- Shared TypeScript types/constants package
- Terraform infrastructure (GCP project, Firebase, Cloud Run)
- GitHub Actions CI/CD: lint, test, deploy backend, EAS mobile builds
- Docker multi-stage build for the API

---

## Phase 2: Authentication & User Registration — ✅ Complete

**Goal:** Users can register and login via social accounts. Backend validates Firebase tokens and manages user records.

- Social login: Google, Apple, Facebook, Twitter/X via `expo-auth-session`
- Server-side OAuth code exchange (client secrets never leave the backend)
- Firebase Admin SDK for custom token creation and verification
- User records in Firestore with repository pattern abstraction
- Secure token storage on mobile (`expo-secure-store`)
- Auth-gated navigation (Login screen vs authenticated screens)
- GDPR compliance: data export (`GET /api/v1/users/me/export`) and account deletion (`DELETE /api/v1/users/me`)
- 11 backend tests passing, TypeScript compiles clean

---

## Phase 3: User Profiles & Photos — Not Started

**Goal:** Users complete a multi-step onboarding after first login, creating a profile with bio, interests, and photos.

### Backend

- **Profile API endpoints:**
  - `PUT /api/v1/profile` — create/update own profile
  - `GET /api/v1/profile/{uid}` — view any user's profile
  - `POST /api/v1/profile/photos/upload-url` — get signed upload URL
  - `POST /api/v1/profile/photos/confirm` — confirm upload + trigger content moderation
  - `DELETE /api/v1/profile/photos/{photo_id}` — remove a photo

- **Photo storage:** Firebase Storage at `photos/{uid}/{photo_id}.webp`. Backend generates signed upload URLs so mobile uploads directly to Storage (large files never route through the API).

- **Content moderation:** Google Cloud Vision SafeSearch API rejects explicit content at upload time.

- **Data model (profile fields on user document):**
  - `bio` — string, max 500 characters
  - `date_of_birth` — date
  - `gender` — string
  - `interested_in` — list of strings
  - `interests` — list of tags (max 20)
  - `photos` — list of `{id, url, thumbnail_url, order, uploaded_at}`

### Mobile

- **Multi-step onboarding** (when `profileComplete === false`):
  1. Display name + date of birth
  2. Gender + interested in
  3. Bio + interests (tag picker)
  4. Photos (1 required, up to 6)

- **Photo uploader component:** Pick photo → resize to 1200px → get signed URL → upload to Firebase Storage → confirm with backend

- **Profile view & edit screens**

- **Updated navigation:** Login → Onboarding → Main app (auth + profile-gated)

---

## Phase 4: AI Chat Companion — Not Started

**Goal:** Users chat with an AI companion that provides empathetic support, relationship guidance, and personal growth insights. Safety guardrails and crisis detection are essential.

> **Note:** The AI provider abstraction layer is already built — `AIProvider` interface, `GeminiProvider` (gemini-2.0-flash), and the companion system prompt exist. This phase adds the chat API, storage, mobile UI, and safety features.

### Backend

- **Chat API endpoints:**
  - `POST /api/v1/chat/message` — send message, receive AI response
  - `GET /api/v1/chat/history?cursor=...&limit=20` — paginated chat history
  - `GET /api/v1/chat/sessions` — list chat sessions
  - `POST /api/v1/chat/sessions` — start a new session
  - `DELETE /api/v1/chat/sessions/{session_id}` — delete session + messages

- **Chat storage:** Firestore at `users/{uid}/chats/{chat_id}/messages/{msg_id}`

- **Rate limiting:** Max 60 messages per hour per user

- **Crisis detection:** Programmatic keyword matching as a safety net on top of the AI's own guardrails. If self-harm keywords are detected, the response prepends region-specific crisis helpline information:
  - Samaritans: 116 123 (24/7)
  - Pieta House: 1800 247 247 (24/7)
  - Crisis Text Line: Text HELLO to 51444

### Mobile

- **Chat screen:** Message bubbles, text input, typing indicator while AI responds
- **Conversation starters** for new users ("Tell me about yourself", "How are you feeling today?")
- **Bottom tab navigation:** Home, Chat, Profile

---

## Phase 5: Discovery & Matching — Not Started

**Goal:** Users discover other profiles and express interest. Simple like/pass with mutual match detection.

> **Design choice:** No swipe gesture — explicit Like/Pass buttons to discourage impulsive behaviour, aligned with Nuslan's philosophy of intentional connection.

### Backend

- **Location:** GPS via `expo-location`, stored as GeoPoint + geohash. Updated on app open (not continuous tracking).
- **Discovery API:**
  - `GET /api/v1/discover?radius_km=50` — paginated candidate profiles (filtered by preferences, excluding seen profiles)
  - `POST /api/v1/discover/{uid}/like` — like a profile
  - `POST /api/v1/discover/{uid}/pass` — pass on a profile
  - `GET /api/v1/matches` — list mutual matches

- **Matching logic:** Mutual match = both users have liked each other. One-sided likes are not visible to the other user.

### Mobile

- **Discover screen:** Card-based profile view with Like/Pass buttons
- **Matches screen:** List of mutual matches
- **Updated tab navigation:** Discover, Chat, Matches, Profile

---

## Future Roadmap (Out of MVP Scope)

These features are not part of the current plan but the architecture is designed to accommodate them:

- **1-to-1 messaging** between matched users (real-time via Firestore listeners)
- **Couples & Connection** — relationship coaching tools, therapist marketplace
- **Youth Guidance** — separate educational app with strict content controls, parental consent, COPPA/GDPR-K compliance
- **Identity verification** — facial recognition, in-person verification
- **Multi-region deployment** — per-region Firestore instances, data residency compliance
- **Database migration** — repository pattern allows swapping Firestore for PostgreSQL/CockroachDB at scale
- **Hybrid AI** — self-hosted models for privacy-sensitive conversations, cloud models for general features
- **Report & block** — user safety features required for App Store approval

---

## Key Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Mono-repo | pnpm + Turborepo | Atomic cross-stack changes, shared CI/CD |
| Cross-platform | React Native (Expo) | Single codebase, fast iteration, EAS for builds |
| Backend | Python / FastAPI | Async, strong AI ecosystem, great DX |
| Auth | Firebase Auth | Managed social login, Apple Sign-In built in |
| Database | Firestore (europe-west1) | Serverless, real-time capable, generous free tier |
| DB abstraction | Repository pattern | Swap Firestore → PostgreSQL later without changing business logic |
| AI | Gemini behind abstraction | Start with Gemini, swap providers via config |
| Photo uploads | Signed URL pattern | Large files go directly to Storage, not through the API |
| Content moderation | Cloud Vision SafeSearch | Blocks explicit content at upload time |
| Discovery UX | Like/Pass buttons (no swipe) | Discourages impulsive behaviour |
| Hosting | Cloud Run + Firebase | Serverless, auto-scaling, pay-per-use |
