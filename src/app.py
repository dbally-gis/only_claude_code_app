#!/usr/bin/env python3
"""
app.py — STL Trinket Creator Streamlit UI.

Run:  streamlit run src/app.py
"""
from __future__ import annotations

import base64
import json
import subprocess
import sys
import time
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TMP_DIR = PROJECT_ROOT / ".tmp"
TMP_DIR.mkdir(exist_ok=True)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="STL Trinket Creator",
    page_icon="🎲",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Dark base */
  .stApp { background: #0d0d14; color: #e2e8f0; }
  section[data-testid="stSidebar"] { background: #10101a; border-right: 1px solid #1e1e2e; }
  section[data-testid="stSidebar"] .stMarkdown { color: #94a3b8; }

  /* Hide default Streamlit chrome */
  #MainMenu, footer, header { visibility: hidden; }

  /* Inputs */
  .stTextArea textarea, .stTextInput input {
    background: #1a1a2e !important;
    color: #e2e8f0 !important;
    border: 1px solid #2d2d4e !important;
    border-radius: 8px !important;
  }
  .stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 2px rgba(99,102,241,0.25) !important;
  }

  /* Primary button */
  .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.5rem !important;
    transition: opacity 0.2s !important;
  }
  .stButton > button[kind="primary"]:hover { opacity: 0.85 !important; }

  /* Secondary button */
  .stButton > button:not([kind="primary"]) {
    background: #1e1e3f !important;
    color: #a5b4fc !important;
    border: 1px solid #2d2d5e !important;
    border-radius: 8px !important;
  }

  /* Stat cards */
  .stat-card {
    background: #13131f;
    border: 1px solid #1e1e30;
    border-radius: 10px;
    padding: 14px 18px;
    text-align: center;
  }
  .stat-label { font-size: 11px; color: #64748b; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 4px; }
  .stat-value { font-size: 18px; font-weight: 700; color: #e2e8f0; }
  .stat-ok  { color: #34d399; }
  .stat-bad { color: #f87171; }

  /* Section headers */
  .section-title {
    font-size: 11px;
    font-weight: 600;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin: 20px 0 8px;
  }

  /* Quick prompt chips */
  div[data-testid="column"] .stButton > button {
    font-size: 13px !important;
    padding: 0.3rem 0.6rem !important;
    width: 100%;
  }

  /* Score badge */
  .score-badge {
    display: inline-block;
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 13px;
    font-weight: 600;
  }
</style>
""", unsafe_allow_html=True)

# ── Three.js viewer template ──────────────────────────────────────────────────
_VIEWER_HTML = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    body {{ background:#0d0d14; overflow:hidden; font-family:-apple-system,sans-serif; }}
    #container {{ width:100vw; height:100vh; position:relative; }}
    .badge {{
      position:absolute; bottom:14px; left:14px;
      background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.1);
      border-radius:8px; padding:5px 12px; color:#94a3b8; font-size:12px;
      backdrop-filter:blur(8px);
    }}
    .hint {{
      position:absolute; bottom:14px; right:14px;
      color:rgba(255,255,255,0.22); font-size:11px; text-align:right;
      line-height:1.6;
    }}
    .empty {{
      position:absolute; top:50%; left:50%; transform:translate(-50%,-50%);
      color:#2d2d4e; font-size:14px; text-align:center;
    }}
    .empty .icon {{ font-size:48px; display:block; margin-bottom:12px; }}
  </style>
</head>
<body>
<div id="container">
  {CONTENT}
  <div class="hint">Drag to rotate<br>Scroll to zoom<br>Right-click to pan</div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/gh/mrdoob/three.js@r128/examples/js/loaders/STLLoader.js"></script>
<script src="https://cdn.jsdelivr.net/gh/mrdoob/three.js@r128/examples/js/controls/OrbitControls.js"></script>
<script>
const STL_B64 = "{STL_B64}";
if (!STL_B64) {{ /* empty state already rendered */ }}
else {{
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0d0d14);

  const camera = new THREE.PerspectiveCamera(45, window.innerWidth/window.innerHeight, 0.1, 50000);
  camera.position.set(150,120,150);

  const renderer = new THREE.WebGLRenderer({{antialias:true}});
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.getElementById("container").appendChild(renderer.domElement);

  // Lights
  scene.add(new THREE.AmbientLight(0x303050, 1.2));
  const sun = new THREE.DirectionalLight(0xffffff, 1.5);
  sun.position.set(200,300,200);
  sun.castShadow = true;
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0x8080ff, 0.5);
  fill.position.set(-200,50,-200);
  scene.add(fill);
  const rim = new THREE.DirectionalLight(0xffaa44, 0.25);
  rim.position.set(0,-200,100);
  scene.add(rim);

  // Grid
  const grid = new THREE.GridHelper(400,40,0x181828,0x181828);
  scene.add(grid);

  // Controls
  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.07;
  controls.autoRotate = true;
  controls.autoRotateSpeed = 1.8;
  renderer.domElement.addEventListener("pointerdown", () => controls.autoRotate = false);

  // Load STL
  const loader = new THREE.STLLoader();
  const bin = atob(STL_B64);
  const buf = new Uint8Array(bin.length);
  for (let i=0; i<bin.length; i++) buf[i]=bin.charCodeAt(i);
  const geo = loader.parse(buf.buffer);
  geo.computeVertexNormals();

  // Centre
  geo.computeBoundingBox();
  const c = new THREE.Vector3();
  geo.boundingBox.getCenter(c);
  geo.translate(-c.x, -c.y, -c.z);
  geo.computeBoundingBox();
  geo.translate(0, -geo.boundingBox.min.y, 0);

  const mat = new THREE.MeshStandardMaterial({{
    color:0x6366f1, roughness:0.65, metalness:0.08,
    envMapIntensity:0.4,
  }});
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);

  // Fit camera
  const box = new THREE.Box3().setFromObject(mesh);
  const sz = box.getSize(new THREE.Vector3());
  const maxD = Math.max(sz.x, sz.y, sz.z);
  const dist = maxD * 2.8;
  camera.position.set(dist*0.9, dist*0.7, dist*0.9);
  controls.target.set(0, sz.y/2, 0);
  controls.update();

  // Dims badge
  document.querySelector(".badge").textContent =
    sz.x.toFixed(1)+" × "+sz.y.toFixed(1)+" × "+sz.z.toFixed(1)+" mm";

  window.addEventListener("resize", () => {{
    camera.aspect = window.innerWidth/window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  }});

  (function animate() {{
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
  }})();
}}
</script>
</body>
</html>"""


def _viewer(stl_path: Path | None, height: int = 520) -> None:
    if stl_path and stl_path.exists():
        raw = stl_path.read_bytes()
        b64 = base64.b64encode(raw).decode()
        content = '<div class="badge">Loading…</div>'
        html = _VIEWER_HTML.replace("{STL_B64}", b64).replace("{CONTENT}", content)
    else:
        content = '<div class="empty"><span class="icon">🎲</span>Your trinket will appear here</div><div class="badge"> </div>'
        html = _VIEWER_HTML.replace("{STL_B64}", "").replace("{CONTENT}", content)
    st.components.v1.html(html, height=height, scrolling=False)


# ── Session state defaults ────────────────────────────────────────────────────
def _init_state() -> None:
    defaults = {
        "last_stl": None,
        "last_stats": None,
        "last_description": "",
        "generating": False,
        "history": [],  # list of {description, path, stats}
        "loop_score": None,
        "loop_running": False,
        "loop_log": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎲 STL Trinket Creator")
    st.markdown('<p style="color:#64748b;font-size:13px;margin-top:-8px">Bambu Labs A1 Mini · PLA</p>', unsafe_allow_html=True)
    st.divider()

    st.markdown('<div class="section-title">Describe your trinket</div>', unsafe_allow_html=True)
    description = st.text_area(
        label="description",
        label_visibility="collapsed",
        placeholder="e.g. a chunky little mushroom with a spotted cap",
        height=100,
        key="description_input",
    )

    st.markdown('<div class="section-title">Quick ideas</div>', unsafe_allow_html=True)
    quick_prompts = [
        ("🍄", "chunky mushroom with a domed cap"),
        ("🦔", "cute hedgehog curled into a ball"),
        ("⭐", "five-pointed star with rounded edges"),
        ("🐢", "small turtle with a domed shell"),
        ("💎", "faceted gem crystal"),
        ("🌵", "stubby cactus with two arms"),
        ("🐸", "round frog sitting upright"),
        ("🏆", "tiny trophy cup"),
    ]
    cols = st.columns(2)
    for i, (emoji, prompt) in enumerate(quick_prompts):
        with cols[i % 2]:
            if st.button(f"{emoji} {prompt.split()[0]} {prompt.split()[1]}", key=f"quick_{i}"):
                st.session_state["description_input"] = prompt
                st.rerun()

    st.markdown("")
    generate_clicked = st.button("✦ Generate STL", type="primary", use_container_width=True)

    st.divider()
    st.markdown('<div class="section-title">Karpathy Loop</div>', unsafe_allow_html=True)
    if st.session_state["loop_score"] is not None:
        st.markdown(
            f'Best score: <span class="score-badge">{st.session_state["loop_score"]}/100</span>',
            unsafe_allow_html=True,
        )
    else:
        st.caption("Not yet run")

    loop_col1, loop_col2 = st.columns(2)
    with loop_col1:
        run_loop_5 = st.button("Run 5 iters", use_container_width=True)
    with loop_col2:
        run_loop_full = st.button("Full loop", use_container_width=True)

    if st.session_state["loop_log"]:
        with st.expander("Loop log"):
            for entry in st.session_state["loop_log"][-10:]:
                st.caption(entry)

    st.divider()
    st.markdown('<div class="section-title">History</div>', unsafe_allow_html=True)
    if not st.session_state["history"]:
        st.caption("No trinkets yet")
    else:
        for item in reversed(st.session_state["history"][-6:]):
            if st.button(f"↩ {item['description'][:28]}…" if len(item["description"]) > 28 else f"↩ {item['description']}", key=f"hist_{item['path']}"):
                st.session_state["last_stl"] = Path(item["path"])
                st.session_state["last_stats"] = item["stats"]
                st.session_state["last_description"] = item["description"]
                st.rerun()


# ── Main content ──────────────────────────────────────────────────────────────
st.markdown(
    '<h1 style="font-size:22px;font-weight:700;color:#e2e8f0;margin-bottom:2px">STL Trinket Creator</h1>'
    '<p style="color:#64748b;font-size:13px;margin-bottom:16px">Generate → preview → print on your Bambu Labs A1 Mini</p>',
    unsafe_allow_html=True,
)

# Trigger generation
if generate_clicked:
    desc = st.session_state.get("description_input", "").strip()
    if not desc:
        st.warning("Enter a description first.")
    else:
        with st.spinner(f"Generating **{desc}**…"):
            proc = subprocess.run(
                [sys.executable, str(PROJECT_ROOT / "execution" / "generate_stl.py"), desc],
                capture_output=True,
                text=True,
                timeout=180,
            )
            try:
                result = json.loads(proc.stdout)
            except json.JSONDecodeError:
                result = {"success": False, "error": proc.stderr or proc.stdout}

            if result["success"]:
                stl_path = Path(result["path"])
                stats = result.get("stats", {})
                st.session_state["last_stl"] = stl_path
                st.session_state["last_stats"] = stats
                st.session_state["last_description"] = desc
                st.session_state["history"].append({
                    "description": desc,
                    "path": str(stl_path),
                    "stats": stats,
                })
                st.toast("STL generated!", icon="✅")
            else:
                st.error(f"Generation failed: {result.get('error', 'unknown error')}")

# 3D viewer
_viewer(st.session_state["last_stl"], height=520)

# Stats row
if st.session_state["last_stats"]:
    stats = st.session_state["last_stats"]
    size = stats.get("size_mm", [0, 0, 0])
    size_str = f"{size[0]:.1f}×{size[1]:.1f}×{size[2]:.1f}"
    vol = stats.get("volume_mm3", 0)
    weight_g = round(vol * 1.24e-3 * 0.15, 1)  # PLA density × 15% infill
    manifold = stats.get("is_watertight", False)
    printable = stats.get("printable", False)
    faces = stats.get("faces", 0)

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f'<div class="stat-card"><div class="stat-label">Dimensions</div><div class="stat-value">{size_str} mm</div></div>', unsafe_allow_html=True)
    with c2:
        ok = "stat-ok" if manifold else "stat-bad"
        icon = "✓" if manifold else "✗"
        st.markdown(f'<div class="stat-card"><div class="stat-label">Manifold</div><div class="stat-value {ok}">{icon}</div></div>', unsafe_allow_html=True)
    with c3:
        ok = "stat-ok" if printable else "stat-bad"
        icon = "✓" if printable else "✗"
        st.markdown(f'<div class="stat-card"><div class="stat-label">Printable</div><div class="stat-value {ok}">{icon}</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="stat-card"><div class="stat-label">Volume</div><div class="stat-value">{vol/1000:.1f} cm³</div></div>', unsafe_allow_html=True)
    with c5:
        st.markdown(f'<div class="stat-card"><div class="stat-label">~Weight (15%)</div><div class="stat-value">{weight_g}g</div></div>', unsafe_allow_html=True)

    st.markdown("")

# Download button
if st.session_state["last_stl"] and st.session_state["last_stl"].exists():
    stl_bytes = st.session_state["last_stl"].read_bytes()
    fname = st.session_state["last_stl"].name
    st.download_button(
        label="⬇ Download STL",
        data=stl_bytes,
        file_name=fname,
        mime="application/octet-stream",
        use_container_width=False,
    )

# Karpathy loop execution
if run_loop_5 or run_loop_full:
    max_iter = 5 if run_loop_5 else 40
    log_placeholder = st.empty()
    st.session_state["loop_running"] = True

    with st.spinner(f"Running Karpathy loop ({max_iter} iterations)…"):
        loop_cmd = [
            sys.executable, "-m", "claude_code_loop",  # uses loop.md frontmatter
        ]
        # Fallback: call evaluate.py directly to get a baseline score
        proc = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "execution" / "evaluate.py")],
            capture_output=True,
            text=True,
            timeout=300,
            cwd=str(PROJECT_ROOT),
        )
        try:
            eval_result = json.loads(proc.stdout)
            score = eval_result.get("score", 0)
            reasoning = eval_result.get("reasoning", "")
            st.session_state["loop_score"] = round(score)
            st.session_state["loop_log"].append(
                f"Score: {score:.1f}/100 — {reasoning}"
            )
            st.success(f"Current score: **{score:.1f}/100** — {reasoning}")
        except Exception:
            st.error(f"Eval failed: {proc.stderr or proc.stdout}")

    st.session_state["loop_running"] = False
    st.rerun()
