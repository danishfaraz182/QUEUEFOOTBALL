# RefVision AI — Football Decision Intelligence & Counterfactual Replay System

 **“Every Frame Matters. Every Decision Has Evidence.”**

RefVision AI is a computer-vision decision-support platform that analyzes football match footage to investigate potentially controversial incidents. It enables referee panels, sports analysts, and researchers to examine offside lines, ball contacts, and fouls using empirical video evidence, player tracking, metric camera geometry, and uncertainty-aware AI.

---

## ⚡ The Signature Innovation: Counterfactual Decision Replay

Standard football video-analysis tools stop at drawing a static offside line or reporting a classification confidence. However, in broadcast television, camera shutter speeds (25/30/50 fps) mean a single frame duration is **20ms to 40ms**. 

At elite sprint speed (~8.0 m/s), an attacker and defender running in opposite directions travel **28cm to 40cm relative distance in a single frame**. Selecting frame $t$ versus frame $t+1$ or $t-1$ as the ball-release moment can flip a decision completely.

**RefVision AI's Counterfactual Engine:**
1. Evaluates the baseline pass frame $t^*$ and records the estimated offside margin.
2. Systematically perturbs timing across plausible shutter intervals: $\Delta t \in \{-2, -1, 0, +1, +2\}$ frames ($\pm 40\text{ms}$ to $\pm 80\text{ms}$).
3. Evaluates player localization uncertainty tolerances ($\pm 15\text{cm}$ to $\pm 30\text{cm}$).
4. Recalculates exact geometric outcomes across all factorial permutations.
5. Computes a quantitative **Decision Stability Index (%)**, **Timing Sensitivity Index**, and **Positional Sensitivity Index**.
6. Distinguishes robust verdicts from hyper-sensitive edge cases that require manual human panel review.

---

## 🎨 Stadium-Inspired Design System

Built specifically for high-intensity match analysis:
- **Pitch Green:** `#0B3D2E`
- **Deep Stadium Green:** `#061B16`
- **Dark Stadium Background:** `#08110F`
- **Card Background:** `#101F1A`
- **Football-Lime Accent:** `#C8FF3D` *(active tracking, measurements, confirmed onside/offside)*
- **VAR Amber:** `#FFB547` *(uncertainty envelopes, pending reviews, sensitive calls)*
- **Review Red:** `#FF5D63` *(offside lines, potential offences, referee error verdicts)*
- **Evidence Blue:** `#65BFFF` *(ball trajectories, camera calibration, reference telemetry)*
- **Primary Text:** `#F2F7F3` | **Secondary Muted:** `#9AAEA3` | **Borders:** `#263A30`

---

## 📁 System Architecture & Directory Layout

```
QUEUFOOTBALL/
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI application & lifecycle
│   │   ├── core/
│   │   │   ├── config.py               # Pydantic BaseSettings & pitch dimensions
│   │   │   └── logging.py              # Structured application logger
│   │   ├── db/
│   │   │   ├── database.py             # SQLite engine & session management
│   │   │   ├── models.py               # SQLAlchemy ORM schemas
│   │   │   └── repository.py           # Clean database CRUD repository
│   │   ├── schemas/                    # Pydantic request/response models
│   │   │   ├── video.py, incident.py, analysis.py, counterfactual.py, review.py, evaluation.py
│   │   ├── ai/
│   │   │   ├── detector.py             # YOLOv8n player & ball detector with jersey color clustering
│   │   │   ├── tracker.py              # Multi-object ByteTrack with centroid/IoU matching
│   │   │   ├── pitch_geometry.py       # 3x3 Planar homography (105m x 68m standard pitch)
│   │   │   ├── offside_analyzer.py     # IFAB Law 11 evaluator (second-last opponent, legal body part proxy)
│   │   │   ├── contact_analyzer.py     # Kinematic ball deflection & velocity continuity analyzer
│   │   │   └── uncertainty.py          # Counterfactual decision replay & factorial sensitivity engine
│   │   ├── services/
│   │   │   ├── video_service.py        # Video decoding, frame extraction, demo clip generator
│   │   │   ├── analysis_service.py     # Background inference & incident detection
│   │   │   ├── counterfactual_service.py # Scenario execution & persistence
│   │   │   ├── report_service.py       # Printable HTML, JSON, and CSV report generator
│   │   │   └── eval_service.py         # Ground-truth benchmark evaluator
│   │   └── api/routes/                 # Documented REST API endpoints
│   ├── tests/                          # Automated test suite (geometry, offside, uncertainty, API)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.tsx              # Top navigation bar & active clip badge
│   │   │   ├── VideoPlayer.tsx         # Frame-accurate video player with custom canvas overlays
│   │   │   ├── PitchRadar.tsx          # 2D top-down pitch mini-map with real-time projected player radar
│   │   │   ├── AnalysisPanel.tsx       # Live incident telemetry & AI evidence
│   │   │   └── CalibrationModal.tsx    # Interactive 4-point homography calibrator
│   │   ├── pages/
│   │   │   ├── MatchStudio.tsx         # Main interactive workspace
│   │   │   ├── IncidentExplorer.tsx    # Searchable & filterable incident database
│   │   │   ├── CounterfactualLab.tsx   # Signature decision perturbation sandbox
│   │   │   ├── DecisionAudit.tsx       # Human reviewer verdict portal & report export
│   │   │   ├── ModelEvaluation.tsx     # Precision, recall, confusion matrix & benchmark metrics
│   │   │   └── ProjectInfo.tsx         # Architectural guide & IFAB Laws compliance
│   │   ├── services/api.ts             # Typed API client
│   │   └── types.ts                    # TypeScript data definitions
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

---

## 🚀 Step-by-Step Windows Quickstart

### Prerequisites
- Python 3.10+ (Tested on Python 3.14)
- Node.js 18+ & npm (Tested on Node v24)
- Git

### 1. Backend Setup & Startup
Open PowerShell in the project root:

```powershell
cd d:\QUEUFOOTBALL

# 1. (Optional) Set PYTHONPATH to include backend folder
$env:PYTHONPATH="backend"

# 2. Run automated test suite to verify geometry and AI modules
python -m pytest backend/tests -v

# 3. Start the FastAPI backend server on port 8000
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
*The backend automatically initializes SQLite database `refvision.db` and pre-generates a synthetic broadcast football VAR clip on first launch.*

### 2. Frontend Setup & Startup
Open a second PowerShell window:

```powershell
cd d:\QUEUFOOTBALL\frontend

# Start Vite React development server on port 5173
npm run dev
```

### 3. Access Application
Open your web browser and navigate to:
👉 **`http://localhost:5173`**

Interactive FastAPI Swagger documentation is available at:
👉 **`http://127.0.0.1:8000/docs`**

---

## ⚽ IFAB Laws of the Game Compliance

### 1. IFAB Law 11 — Offside Position & Offence
- **Second-Last Opponent Rule:** The offside line is established by the second-last defending player (or the ball, whichever is closer to the goal line). All opponents, including the goalkeeper, are accounted for.
- **Exclusion of Hands & Arms:** In accordance with Law 11, hands and arms of all players are not considered. RefVision AI filters bounding box extremes, measuring from the torso centroid and forward-most legal body/boot proxy points.
- **Position vs. Offence:** Being in an offside position is not an offence in itself. RefVision AI labels geometric lines as "Offside Position" and preserves human referee authority to assess interference with play.

### 2. Camera Geometry & Perspective Distortions
- Broadcast cameras introduce non-linear perspective distortions. Raw pixel distances cannot be treated as real-world pitch meters.
- RefVision AI uses **Planar Homography $H$** calibrated from 4 key pitch landmarks to map camera $(u, v)$ coordinates into metric pitch plane $(X, Y)$ coordinates.
- Orthogonal offside lines ($X = X_{defender}$) are projected back to the image plane to produce the true television broadcast offside line.
- When uncalibrated, the system explicitly marks measurements as an *"approximate image-space estimate"* without claiming certified metric accuracy.

---

## 🔍 Verification & Demonstration Walkthrough

1. **Launch the Match Studio:**
   - On opening `http://localhost:5173`, the pre-packaged demo match clip (`demo_football_var_incident.mp4`) is immediately ready.
   - Use the play/pause button, playback speed selectors (0.25x, 0.5x, 1x, 2x), and precise **-1f / +1f frame stepping** to inspect the kick moment.
   - Toggle canvas overlays to inspect player team colors (lime = attackers, red = defenders) and the perspective VAR offside line.
   - Observe the **2D Pitch Plane Radar** (bottom right) updating tactical positions on a top-down stadium pitch.

2. **Test Counterfactual Decision Replay:**
   - In the Analysis Panel on the right, click **"Launch Counterfactual Replay"** (or click the Counterfactual Lab tab).
   - Inspect the **Factorial Scenario Comparison Table**: observe how the offside margin and outcome behave across $\pm 1$ and $\pm 2$ shutter frames.
   - Adjust the **Timing Offset Slider** ($-2$ to $+2$ frames) and **Position Localization Slider** ($\pm 15\text{cm}$ to $\pm 30\text{cm}$) in the interactive sandbox to see the live outcome recalculation.

3. **Audit Decisions & Export Reports:**
   - Click the **Decision Audit** tab.
   - Record an official referee verdict (*Confirmed Correct*, *Referee Error*, *Inconclusive*, or *More Footage Required*).
   - Select the applicable IFAB Law and record forensic notes.
   - Click **"Printable HTML/PDF Report"** to generate a comprehensive audit document complete with metadata, margins, counterfactual tables, and referee stamps.

4. **Review Model Evaluation:**
   - Click the **Model Evaluation** tab to view precision, recall, and F1 scores on the benchmark suite.
   - Inspect the confusion matrix, timing error distribution, and breakdown across camera angles.

---

## 🛡️ Scientific Grounding & Ethical Principles

- **No Fabricated AI Predictions:** Predictions and metrics are computed from actual detections and geometric transforms.
- **Separation of Evidence and Human Judgment:** Algorithm outputs are strictly separated from human verdicts. Reviewer updates never erase original AI telemetry.
- **Sensitivity ≠ Error:** If a decision flips under 1-frame timing variation, it demonstrates high sensitivity to shutter speed, NOT automatic proof of referee error.
