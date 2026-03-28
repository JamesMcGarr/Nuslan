# Nuslan

A dating app focused on mental health, personal growth, and genuine human connection.

## Architecture

```
nuslan/
├── apps/
│   └── mobile/          # React Native (Expo) — iOS + Android
├── services/
│   └── api/             # Python / FastAPI backend
├── packages/
│   └── shared/          # Shared TypeScript types & constants
├── infra/               # Terraform IaC for GCP / Firebase
└── .github/workflows/   # CI/CD pipelines
```

## Tech Stack

| Layer | Technology |
|---|---|
| Mobile | React Native + Expo (TypeScript) |
| Backend | Python / FastAPI |
| Auth | Firebase Authentication |
| Database | Cloud Firestore (europe-west1) |
| Storage | Firebase Storage |
| AI | Google Gemini (swappable provider) |
| Hosting | Google Cloud Run |
| IaC | Terraform |
| CI/CD | GitHub Actions + EAS Build |

## Getting Started

### Prerequisites

- Node.js >= 20 (recommend using [nvm](https://github.com/nvm-sh/nvm))
- Python >= 3.12
- [uv](https://docs.astral.sh/uv/) (Python package manager)
- [Expo CLI](https://docs.expo.dev/get-started/installation/)
- iOS Simulator (macOS) and/or Android Emulator

### Setup

```bash
# 1. Clone the repo
git clone <repo-url> && cd nuslan

# 2. Install JS dependencies (mobile + shared)
npm install

# 3. Set up Python backend
cd services/api
python3 -m venv .venv
source .venv/bin/activate
pip install uv
uv pip install -e ".[dev]"
cp .env.example .env
# Edit .env with your Firebase credentials and Gemini API key

# 4. Run the API locally
uvicorn app.main:app --reload --port 8000
# Health check: http://localhost:8000/health

# 5. Run the mobile app (new terminal)
cd apps/mobile
npx expo start
```

### Running Tests

```bash
# Backend
cd services/api && pytest tests/ -v

# Mobile (type check)
cd apps/mobile && npx tsc --noEmit
```

## Deployment

### Backend (Cloud Run)

Automatic on push to `main` when files in `services/api/` change.
See [.github/workflows/deploy-api.yml](.github/workflows/deploy-api.yml).

**Required GitHub Secrets:**
- `GCP_PROJECT_ID`
- `GCP_WORKLOAD_IDENTITY_PROVIDER`
- `GCP_SERVICE_ACCOUNT`

### Mobile (EAS Build)

Triggered manually or on push to `release/*` branches.
See [.github/workflows/mobile-build.yml](.github/workflows/mobile-build.yml).

**Required GitHub Secrets:**
- `EXPO_TOKEN`

### Infrastructure (Terraform)

```bash
cd infra
cp terraform.tfvars.example terraform.tfvars  # Edit with your project ID
terraform init
terraform plan
terraform apply
```

## Project Roadmap

- [x] Phase 1: Project scaffolding & CI/CD pipeline
- [ ] Phase 2: Authentication & social login
- [ ] Phase 3: User profiles & photos
- [ ] Phase 4: AI chat companion
- [ ] Phase 5: GPS & location-based discovery
- [ ] Phase 6: Matching & swiping
- [ ] Phase 7: Real-time messaging
- [ ] Phase 8: Identity verification
- [ ] Phase 9: Couples counseling features
- [ ] Phase 10: Multi-region expansion
