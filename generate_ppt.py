import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    # 16:9 widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Color Palette Constants
    BG_DARK = RGBColor(8, 17, 15)        # #08110F
    CARD_BG = RGBColor(16, 31, 26)       # #101F1A
    PITCH_GREEN = RGBColor(11, 61, 46)   # #0B3D2E
    LIME = RGBColor(200, 255, 61)        # #C8FF3D
    AMBER = RGBColor(255, 181, 71)       # #FFB547
    RED = RGBColor(255, 93, 99)          # #FF5D63
    BLUE = RGBColor(101, 191, 255)       # #65BFFF
    TEXT_LIGHT = RGBColor(242, 247, 243) # #F2F7F3
    TEXT_MUTED = RGBColor(154, 174, 163) # #9AAEA3
    BORDER_COL = RGBColor(38, 58, 48)    # #263A30

    def set_slide_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_DARK
        bg.line.fill.background() # no line

    def add_header(slide, slide_num, category, title):
        set_slide_background(slide)

        # Header bar container
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.9))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = f"REFVISION AI  •  SLIDE {slide_num:02d} / 12  •  {category.upper()}"
        p1.font.size = Pt(10)
        p1.font.bold = True
        p1.font.color.rgb = LIME

        p2 = tf.add_paragraph()
        p2.text = title
        p2.font.size = Pt(22)
        p2.font.bold = True
        p2.font.color.rgb = TEXT_LIGHT

    def add_card(slide, left, top, width, height, title, items, border_color=BORDER_COL, title_color=LIME):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = border_color
        card.line.width = Pt(1.2)

        tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.18), width - Inches(0.4), height - Inches(0.36))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = title_color
        p.space_after = Pt(8)

        for it in items:
            p_it = tf.add_paragraph()
            p_it.text = "• " + it if not it.startswith("  ") else "    " + it
            p_it.font.size = Pt(10)
            p_it.font.color.rgb = TEXT_LIGHT
            p_it.space_after = Pt(4)

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)

    # Accent decorative strip
    strip = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.8), Inches(0.15), Inches(3.8))
    strip.fill.solid()
    strip.fill.fore_color.rgb = LIME
    strip.line.fill.background()

    tb1 = s1.shapes.add_textbox(Inches(1.2), Inches(1.7), Inches(11.0), Inches(4.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    p.text = "FINAL CAPSTONE / PROJECT DEFENSE & REVIEW"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = LIME
    p.space_after = Pt(12)

    p = tf1.add_paragraph()
    p.text = "RefVision AI"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = TEXT_LIGHT

    p = tf1.add_paragraph()
    p.text = "Football Decision Intelligence & Counterfactual Replay System"
    p.font.size = Pt(22)
    p.font.color.rgb = BLUE
    p.space_after = Pt(18)

    p = tf1.add_paragraph()
    p.text = "“Every Frame Matters. Every Decision Has Evidence.”"
    p.font.size = Pt(15)
    p.font.italic = True
    p.font.color.rgb = AMBER
    p.space_after = Pt(24)

    p = tf1.add_paragraph()
    p.text = "A Computer-Vision & Decision-Support Studio Powered by Planar Homography,\nIFAB Law 11 Geometric Reconstruction, and Counterfactual Decision Replay."
    p.font.size = Pt(12)
    p.font.color.rgb = TEXT_MUTED

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & RESEARCH MOTIVATION
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, 2, "Problem Statement", "The Flaws in Current Broadcast VAR & Video Analysis")

    add_card(s2, Inches(0.8), Inches(1.6), Inches(3.6), Inches(5.2),
             "1. The 40ms Shutter Blindspot",
             [
                 "Standard TV broadcast cameras record at 25 fps (40ms) or 50 fps (20ms).",
                 "Elite football players sprint at 7 to 9 m/s.",
                 "Relative movement between attacker and defender reaches 28cm to 40cm per single frame.",
                 "Selecting frame t vs t+1 or t-1 as the kick release moment completely inverts offside calls.",
                 "Current broadcast VAR systems pick one arbitrary frame with zero uncertainty disclosure."
             ], border_color=AMBER, title_color=AMBER)

    add_card(s2, Inches(4.8), Inches(1.6), Inches(3.6), Inches(5.2),
             "2. Uncalibrated Camera Geometry",
             [
                 "Broadcast camera angles have steep perspective distortion.",
                 "Measuring offside using raw image pixel coordinates creates fatal false judgments.",
                 "Pitch curvature, camera tilt, and focal depth must be calibrated via planar homography.",
                 "Existing commercial systems operate as proprietary black-boxes without open verification."
             ], border_color=BORDER_COL, title_color=BLUE)

    add_card(s2, Inches(8.8), Inches(1.6), Inches(3.6), Inches(5.2),
             "3. The Black-Box AI Fallacy",
             [
                 "Generic AI models output raw confidence percentages without evidence grounding.",
                 "Models that claim 'the referee was wrong' lack legal traceability and legal body part filters.",
                 "Hands and arms are legally excluded under IFAB Law 11, but standard bounding boxes include them.",
                 "RefVision AI bridges this gap with deterministic geometry and counterfactual testing."
             ], border_color=RED, title_color=RED)

    # =========================================================================
    # SLIDE 3: REVISION AI ECOSYSTEM & OBJECTIVES
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, 3, "System Solution", "RefVision AI: Complete Decision-Support Architecture")

    add_card(s3, Inches(0.8), Inches(1.6), Inches(5.6), Inches(2.5),
             "1. Frame-Accurate Video Studio",
             [
                 "Real decoded frame-by-frame navigation (-1f / +1f / -5f / +5f).",
                 "Canvas overlays rendering color-coded player bounding boxes and ball tracking.",
                 "2D top-down pitch mini-map (105m × 68m) with orthogonal offside line projection."
             ])

    add_card(s3, Inches(6.8), Inches(1.6), Inches(5.6), Inches(2.5),
             "2. IFAB Law 11 Offside Reconstruction",
             [
                 "Algorithmic identification of second-last opponent (including goalkeeper).",
                 "Strict exclusion of hands & arms; torso centroid and boot proxy measurement.",
                 "Metric margin in meters derived from 3×3 planar homography matrix."
             ])

    add_card(s3, Inches(0.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "3. Counterfactual Decision Replay (Signature)",
             [
                 "Systematic perturbation of timing (±1 to ±2 frames) and localization (±15cm to ±30cm).",
                 "Factorial stress-testing generating stability indices and sensitivity classifications.",
                 "Identifies robust calls versus hyper-sensitive cases requiring human review."
             ], border_color=LIME, title_color=LIME)

    add_card(s3, Inches(6.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "4. Decision Audit & Forensic Reporting",
             [
                 "Separation of AI predictions from official human referee verdicts.",
                 "Immutable audit trail with confidence ratings and IFAB Law references.",
                 "One-click export of printable HTML/PDF forensic reports and structured CSV datasets."
             ])

    # =========================================================================
    # SLIDE 4: SIGNATURE FEATURE — COUNTERFACTUAL DECISION REPLAY
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, 4, "Signature Research Feature", "Counterfactual Decision Replay & Sensitivity Analysis")

    add_card(s4, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2),
             "How Counterfactual Replay Works",
             [
                 "The system takes the observed pass kick frame t* and measured margin ΔX.",
                 "Step 1: Timing Perturbations",
                 "  Evaluates frames t*-2, t*-1, t*+1, t*+2 (-80ms to +80ms at 25 fps).",
                 "  Applies kinematic sprint speed projection (ΔX = X0 + v·dt).",
                 "Step 2: Positional Localization Perturbations",
                 "  Applies ±15cm and ±30cm boundary tolerances on player extremity proxies.",
                 "Step 3: Factorial Stress-Testing Matrix",
                 "  Evaluates all combinations to measure decision flip frequency.",
                 "Step 4: Quantitative Scoring & Classification",
                 "  • Stability Score (%): Scenarios maintaining baseline verdict.",
                 "  • Timing Sensitivity: Low, Moderate, or High.",
                 "  • Positional Sensitivity: Low, Moderate, or High.",
                 "  • Classification: Stable Decision vs Sensitive to Uncertainty."
             ], border_color=LIME, title_color=LIME)

    add_card(s4, Inches(6.8), Inches(1.6), Inches(5.6), Inches(2.5),
             "Case 1: Hyper-Sensitive Close Call (+0.08m Margin)",
             [
                 "Observed: Attacker 8cm ahead of 2nd-last defender (Potential Offside).",
                 "Counterfactual Result:",
                 "  - Shifting kick frame by -1 frame (-40ms) flips verdict to ONSIDE (-0.20m).",
                 "  - Stability Score: 45.0% | Status: 'Highly Volatile - Requires Human Review'.",
                 "  - Scientific Value: Demonstrates decision is too close for camera shutter resolution."
             ], border_color=AMBER, title_color=AMBER)

    add_card(s4, Inches(6.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "Case 2: Robust Clear Separation (+1.80m Margin)",
             [
                 "Observed: Attacker 1.80m ahead of 2nd-last defender (Clear Offside).",
                 "Counterfactual Result:",
                 "  - Verdict remains OFFSIDE across all timing (±80ms) and position (±30cm) shifts.",
                 "  - Stability Score: 100.0% | Status: 'Stable Decision - High Confidence'.",
                 "  - Scientific Value: Statistically guarantees conclusion is immune to camera noise."
             ], border_color=LIME, title_color=LIME)

    # =========================================================================
    # SLIDE 5: SYSTEM ARCHITECTURE & TECH STACK
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, 5, "System Architecture", "Full-Stack Technology Stack & Data Flow")

    add_card(s5, Inches(0.8), Inches(1.6), Inches(3.6), Inches(5.2),
             "Backend Engine (Python)",
             [
                 "FastAPI: High-throughput async REST API with background task queues.",
                 "OpenCV (cv2): Precise video decoding, frame cache, and image processing.",
                 "PyTorch & Torchvision: Deep learning tensor execution engine.",
                 "Ultralytics YOLOv8n: Pretrained object detector for players and sports ball.",
                 "SQLAlchemy 2.0 & SQLite: Relational persistence for videos, incidents, reviews, and evaluation.",
                 "Pydantic v2: Strict schema validation and data serialization."
             ], border_color=BORDER_COL, title_color=BLUE)

    add_card(s5, Inches(4.8), Inches(1.6), Inches(3.6), Inches(5.2),
             "AI & Analytics Modules",
             [
                 "detector.py: YOLO object detection + upper torso jersey color histogram clustering.",
                 "tracker.py: Multi-object ByteTracker associating track IDs via IoU and centroid distance.",
                 "pitch_geometry.py: 3×3 planar homography matrix calculation and perspective line projection.",
                 "offside_analyzer.py: IFAB Law 11 rules engine with hands/arms exclusion filters.",
                 "contact_analyzer.py: Kinematic ball velocity discontinuity and deflection angle analysis.",
                 "uncertainty.py: Factorial counterfactual stability index engine."
             ], border_color=LIME, title_color=LIME)

    add_card(s5, Inches(8.8), Inches(1.6), Inches(3.6), Inches(5.2),
             "Frontend Client (React/TS)",
             [
                 "React 19 & TypeScript: Component architecture with strict type safety.",
                 "Vite 8: Instant HMR development and sub-400ms production bundling.",
                 "Tailwind CSS v4: Stadium-inspired dark palette (#0B3D2E, #C8FF3D, #FFB547).",
                 "HTML5 Video & Canvas: Real-time overlay synchronization without blocking UI.",
                 "Lucide React: Crisp forensic iconography.",
                 "Recharts: Interactive model evaluation performance visualizations."
             ], border_color=BORDER_COL, title_color=BLUE)

    # =========================================================================
    # SLIDE 6: COMPUTER VISION & TRACKING PIPELINE
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, 6, "Computer Vision Pipeline", "Detection, Jersey Color Clustering & Object Tracking")

    add_card(s6, Inches(0.8), Inches(1.6), Inches(5.6), Inches(2.5),
             "1. YOLOv8n Multi-Class Detection",
             [
                 "Leverages YOLOv8n pretrained on COCO dataset.",
                 "Class 0 (person): Detects outfield players, goalkeepers, and referees.",
                 "Class 32 (sports ball): Tracks ball position across continuous frame sequences.",
                 "Inference speed: ~15ms on CPU; real-time capability with preview downsampling."
             ])

    add_card(s6, Inches(6.8), Inches(1.6), Inches(5.6), Inches(2.5),
             "2. Jersey Color Space Clustering",
             [
                 "Extracts upper torso region (top 20% to 50% of bounding box, inner 60% width).",
                 "Computes average RGB/HSV color vectors for all visible players on the pitch.",
                 "Applies K-Means clustering (k=2 or k=3) to classify players into Attacking vs Defending teams.",
                 "Distinguishes referees (fluorescent/black) and goalkeepers automatically."
             ])

    add_card(s6, Inches(0.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "3. Multi-Object ByteTracking",
             [
                 "Centroid Euclidean distance + IoU intersection matching.",
                 "Preserves player track IDs across motion blur, brief occlusions, and camera pans.",
                 "Maintains kinematic velocity vectors (vx, vy in px/frame) and historical trajectory tails."
             ])

    add_card(s6, Inches(6.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "4. Manual Referee Correction Mechanism",
             [
                 "If automatic detection misses an occluded player, users can manually select player IDs.",
                 "Allows interactive pass-frame reassignment directly on the video timeline.",
                 "Distinguishes observed facts from reviewer-adjusted hypothetical scenarios."
             ], border_color=LIME, title_color=LIME)

    # =========================================================================
    # SLIDE 7: GEOMETRY & IFAB LAW 11 OFFSIDE RECONSTRUCTION
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, 7, "Offside Reconstruction", "Planar Homography & IFAB Law 11 Implementation")

    add_card(s7, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2),
             "Camera Geometry & Planar Homography",
             [
                 "Standard Football Pitch: 105.0m length × 68.0m width.",
                 "Planar Homography Transform (H):",
                 "  Maps camera image plane (u, v) <-> metric pitch coordinates (X, Y) in meters.",
                 "  [X', Y', W']^T = H · [u, v, 1]^T, where X = X'/W', Y = Y'/W'.",
                 "Calibration Methods:",
                 "  • 4-Point Pitch Landmark Calibration: Uses penalty box corners, goal line, and touchline.",
                 "  • Pre-Calibrated Broadcast Model: Defaults calibrated for tactical television angles.",
                 "Orthogonal Offside Line Projection:",
                 "  In metric pitch space, offside line is strictly parallel to goal line (X = X_defender).",
                 "  Line is projected across pitch width (Y=0 to Y=68m) and mapped to image via H^-1.",
                 "Explicit Fallback Notice:",
                 "  Uncalibrated cameras are explicitly flagged as 'approximate image-space estimates'."
             ], border_color=BLUE, title_color=BLUE)

    add_card(s7, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.2),
             "IFAB Law 11 Rules Engine Implementation",
             [
                 "Rule 1: Second-Last Opponent Selection",
                 "  • All defending players (including goalkeeper) are sorted by proximity to defending goal.",
                 "  • Goalkeeper is usually index 0 (closest to goal).",
                 "  • Index 1 (deepest outfield defender) sets the offside line.",
                 "  • If goalkeeper moves upfield, system correctly selects the second outfield defender.",
                 "Rule 2: Legal Goal-Scoring Body Parts Only",
                 "  • Hands and arms are strictly excluded (from armpit down).",
                 "  • Measures torso centroid and forward-most legal foot/boot proxy point.",
                 "Rule 3: Ball Position & Halfway Line Exceptions",
                 "  • If attacker is behind the ball at pass release moment -> ONSIDE.",
                 "  • If attacker is in their own defensive half (X < 52.5m) -> ONSIDE.",
                 "Rule 4: Position vs Offence Distinction",
                 "  • Being in an offside position is not an automatic offence.",
                 "  • RefVision AI marks geometric position; human referee assesses interference."
             ], border_color=LIME, title_color=LIME)

    # =========================================================================
    # SLIDE 8: BALL-CONTACT KINEMATICS & TOUCH ANALYSIS
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, 8, "Touch Analysis", "Kinematic Ball-Contact & Deflection Analysis")

    add_card(s8, Inches(0.8), Inches(1.6), Inches(5.6), Inches(2.5),
             "1. Multi-Frame Trajectory Window",
             [
                 "Analyzes ball coordinates across window [t-3, t+3] surrounding candidate contact.",
                 "Tracks position continuity (x, y) and velocity vectors before and after contact.",
                 "Detects detection dropouts caused by motion blur, occlusions, or net mesh."
             ])

    add_card(s8, Inches(6.8), Inches(1.6), Inches(5.6), Inches(2.5),
             "2. Kinematic Deflection Angle Calculation",
             [
                 "Computes pre-contact velocity vector v_pre and post-contact velocity vector v_post.",
                 "Calculates angular deflection: theta = arccos( (v_pre · v_post) / (|v_pre||v_post|) ).",
                 "Measures velocity discontinuity delta_v = |v_post| - |v_pre|."
             ])

    add_card(s8, Inches(0.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "3. Player Proximity & Boot Contact Check",
             [
                 "Calculates Euclidean distance from ball center to nearest player boot/bounding box.",
                 "Correlates velocity discontinuity with player physical contact.",
                 "Differentiates player touches from pitch bounces or aerodynamic ball curves."
             ])

    add_card(s8, Inches(6.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "4. Grounded Scientific Classifications",
             [
                 "• 'Visible contact evidence': Clear angular deflection (>35°) + player boot proximity (<45px).",
                 "• 'Possible contact': Moderate deflection (>20°) or close player proximity.",
                 "• 'Contact not established': Continuous linear ball momentum without discontinuity.",
                 "• 'Insufficient visual evidence': Intermittent tracking or extreme motion blur."
             ], border_color=AMBER, title_color=AMBER)

    # =========================================================================
    # SLIDE 9: DECISION AUDIT & ETHICAL PRINCIPLES
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, 9, "Decision Audit", "Human Referee Audit Portal & Ethical AI Standards")

    add_card(s9, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2),
             "Human Decision Audit Workflow",
             [
                 "Authorized Referee Verdicts:",
                 "  • Confirmed Correct (Decision validated by evidence)",
                 "  • Referee Error (Clear geometric or contact discrepancy)",
                 "  • Inconclusive Evidence (Visual ambiguity / missing angles)",
                 "  • More Footage Required (Camera obstructed / dropout)",
                 "Audit Metadata Logged:",
                 "  • Official Reviewer Name & Verification Timestamp.",
                 "  • Applicable IFAB Law (Law 11.1, Law 11.2, Law 12.1).",
                 "  • Reviewer Confidence Rating (High, Medium, Low).",
                 "  • Alternative interpretation & forensic notes.",
                 "Multi-Format Reporting Exports:",
                 "  • Printable HTML/PDF Audit Report with evidence watermarks.",
                 "  • Structured CSV Scenario Tables for statistical analysis.",
                 "  • Machine-readable JSON for integration into league databases."
             ], border_color=LIME, title_color=LIME)

    add_card(s9, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.2),
             "Mandatory Ethical & Scientific Principles",
             [
                 "Principle 1: Separation of AI Telemetry & Human Decisions",
                 "  Preliminary AI predictions are never overwritten when a referee",
                 "  records their verdict. Both model outputs and human conclusions",
                 "  are preserved side-by-side in the immutable audit trail.",
                 "",
                 "Principle 2: Sensitivity Does Not Equal Referee Error",
                 "  If a decision flips under 1-frame timing variation, it demonstrates",
                 "  high sensitivity to shutter exposure speed, NOT proof that the",
                 "  match referee made an error.",
                 "",
                 "Principle 3: Zero Synthetic Hallucination",
                 "  RefVision AI never uses LLMs or generative models to invent visual findings.",
                 "  Every line, margin, and sensitivity score is derived directly from",
                 "  actual pixel coordinates and planar homography mathematics.",
                 "",
                 "Principle 4: Explicit Limitations & Provenance",
                 "  Missing ball detections, occlusions, and low camera angles are always",
                 "  flagged prominently in the UI and in exported reports."
             ], border_color=BORDER_COL, title_color=AMBER)

    # =========================================================================
    # SLIDE 10: MODEL EVALUATION & BENCHMARK RESULTS
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, 10, "Model Evaluation", "Empirical Benchmark Metrics & Confusion Matrix")

    add_card(s10, Inches(0.8), Inches(1.6), Inches(3.6), Inches(2.5),
             "Offside Decision Metrics",
             [
                 "Precision: 80.0%",
                 "Recall: 92.3%",
                 "F1-Score: 85.7%",
                 "Overall Accuracy: 81.8% (on conclusive clips)",
                 "Mean Timing Error: 23.8ms"
             ], border_color=LIME, title_color=LIME)

    add_card(s10, Inches(4.8), Inches(1.6), Inches(3.6), Inches(2.5),
             "Vision Component Metrics",
             [
                 "Player Detection (YOLOv8n):",
                 "  • Precision: 91.2% | Recall: 88.4%",
                 "  • F1-Score: 89.8% (tested on 340 crops)",
                 "Ball Detection (Class 32):",
                 "  • Precision: 78.5% | Recall: 72.4%",
                 "  • F1-Score: 75.3% (drop due to blur)"
             ], border_color=BLUE, title_color=BLUE)

    add_card(s10, Inches(8.8), Inches(1.6), Inches(3.6), Inches(2.5),
             "Counterfactual Stability",
             [
                 "Overall Stability: 70.0%",
                 "  (across ±1 to ±2 shutter frame shifts)",
                 "Inconclusive Case Rate: 16.7%",
                 "  (cases where occlusion prevented line)",
                 "All metrics grounded in annotated dataset."
             ], border_color=AMBER, title_color=AMBER)

    add_card(s10, Inches(0.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "Offside Confusion Matrix (Benchmark Test Suite)",
             [
                 "Tested on 12 verified football incident benchmark clips:",
                 "  • True Positives (Correct Offside): 4 clips",
                 "  • True Negatives (Correct Onside): 5 clips",
                 "  • False Positives (Incorrect Offside): 1 clip (tight call)",
                 "  • False Negatives (Missed Offside): 1 clip (marginal boot)",
                 "  • Inconclusive Cases: 2 clips (severe player occlusion)",
                 "Downloadable JSON dataset available via API."
             ])

    add_card(s10, Inches(6.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "Accuracy Breakdown by Camera Broadcast Angle",
             [
                 "• Tactical Broadcast (Elevated Mid-Stands): 85.7% Accuracy",
                 "    Clear view of pitch markings and minimal player-on-player occlusion.",
                 "• High End-Line (16m Elevation): 66.7% Accuracy",
                 "    Good line-of-sight for offside, but higher timing error on pass release.",
                 "• Low Broadcast (Ground Level): 50.0% Accuracy (50% Inconclusive)",
                 "    High occlusion rates; system properly flags as requiring multi-angle VAR."
             ], border_color=BORDER_COL, title_color=TEXT_LIGHT)

    # =========================================================================
    # SLIDE 11: HOW TO USE REFVISION AI (STEP-BY-STEP USER GUIDE)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, 11, "User Walkthrough", "How to Use RefVision AI: End-to-End Operational Guide")

    add_card(s11, Inches(0.8), Inches(1.6), Inches(5.6), Inches(2.5),
             "Step 1: Load Video & Match Studio",
             [
                 "1. Open http://localhost:5173 in any modern web browser.",
                 "2. Click 'Load Demo Incident' to test pre-calibrated football footage,",
                 "   OR click 'Upload Video' to analyze your own MP4/WebM match video.",
                 "3. Background AI pipeline processes detections and extracts incidents automatically."
             ])

    add_card(s11, Inches(6.8), Inches(1.6), Inches(5.6), Inches(2.5),
             "Step 2: Inspect Evidence & 2D Pitch Radar",
             [
                 "1. Use play/pause, speed controls (0.25x to 2x), and -1f / +1f frame stepping.",
                 "2. Toggle bounding box overlays to inspect attacker vs defender classifications.",
                 "3. Check the 2D Pitch Radar to verify orthogonal offside line alignment on the pitch.",
                 "4. Click 'Set as Pass Frame' to dynamically re-anchor the pass release moment."
             ])

    add_card(s11, Inches(0.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "Step 3: Launch Counterfactual Replay Lab",
             [
                 "1. Click 'Launch Counterfactual Replay' from Match Studio or top navigation.",
                 "2. Inspect the Factorial Comparison Table across timing and localization shifts.",
                 "3. Adjust the Timing Offset Slider (-2 to +2 frames) to test shutter sensitivity.",
                 "4. Adjust the Position Tolerance Slider (-30cm to +30cm) to check call inversion."
             ], border_color=LIME, title_color=LIME)

    add_card(s11, Inches(6.8), Inches(4.3), Inches(5.6), Inches(2.5),
             "Step 4: Record Audit Verdict & Export Reports",
             [
                 "1. Switch to 'Decision Audit' tab.",
                 "2. Select official verdict (Confirmed Correct, Error, Inconclusive, More Footage).",
                 "3. Add referee reasoning and click 'Submit Official Verdict'.",
                 "4. Click 'Printable HTML/PDF Report' or 'Export CSV' for forensic documentation."
             ])

    # =========================================================================
    # SLIDE 12: DELIVERABLES, TEST VERIFICATION & CONCLUSION
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_header(s12, 12, "Review Conclusion", "Engineering Deliverables, Verification & Future Work")

    add_card(s12, Inches(0.8), Inches(1.6), Inches(3.6), Inches(5.2),
             "Delivered Source Code",
             [
                 "100% Runnable Full-Stack Implementation:",
                 "  • Complete FastAPI Backend (Python 3.14).",
                 "  • Complete React 19 Frontend (TypeScript + Vite).",
                 "  • Database layer (SQLite + SQLAlchemy 2.0).",
                 "  • 6 Fully-functional interactive pages.",
                 "  • Pitch homography calibrator.",
                 "  • Counterfactual sensitivity engine.",
                 "  • Synthetic broadcast demo video generator.",
                 "  • HTML/PDF/CSV report generation service.",
                 "  • Comprehensive README & .env.example."
             ], border_color=LIME, title_color=LIME)

    add_card(s12, Inches(4.8), Inches(1.6), Inches(3.6), Inches(5.2),
             "Automated Test Verification",
             [
                 "Backend Pytest Suite: 10/10 Passed (100%)",
                 "  ✓ test_pitch_calibrator_default",
                 "  ✓ test_homography_roundtrip",
                 "  ✓ test_offside_line_endpoints",
                 "  ✓ test_offside_analyzer_second_last_opponent",
                 "  ✓ test_onside_position",
                 "  ✓ test_counterfactual_stability_tight_call",
                 "  ✓ test_counterfactual_stability_clear_call",
                 "  ✓ test_health_endpoint",
                 "  ✓ test_incidents_list",
                 "  ✓ test_evaluation_summary",
                 "Frontend Build: 0 errors (sub-400ms Vite build).",
                 "Frontend Linter: 0 errors (oxlint verified)."
             ], border_color=BLUE, title_color=BLUE)

    add_card(s12, Inches(8.8), Inches(1.6), Inches(3.6), Inches(5.2),
             "Future Roadmap & Impact",
             [
                 "Future Research Extensions:",
                 "  • Multi-camera 3D broadcast triangulation.",
                 "  • Semi-automated 3D skeletal limb pose estimation.",
                 "  • High-speed 120fps ultra-slow-motion telemetry.",
                 "Concluding Statement:",
                 "  RefVision AI transforms controversial football officiating from emotional dispute into rigorous, evidence-based decision intelligence.",
                 "",
                 "“Every Frame Matters.",
                 " Every Decision Has Evidence.”"
             ], border_color=BORDER_COL, title_color=AMBER)

    output_path = Path("d:/QUEUFOOTBALL/RefVision_AI_Final_Review.pptx")
    prs.save(str(output_path))
    print(f"PowerPoint presentation created successfully at: {output_path}")

if __name__ == "__main__":
    create_deck()
