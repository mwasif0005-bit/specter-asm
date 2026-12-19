import webview
import threading
import time
from ui.audio_effects import CyberAudioEngine

GATEWAY_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
  body {
    background: #010608;
    color: #00ffcc;
    font-family: 'Consolas', 'Courier New', monospace;
    height: 100vh;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  canvas#bg-canvas {
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    z-index: 0;
  }
  .scanlines {
    position: fixed;
    inset: 0;
    background: repeating-linear-gradient(
      to bottom,
      rgba(0, 255, 204, 0.03) 0px,
      rgba(0, 255, 204, 0.03) 1px,
      transparent 1px,
      transparent 3px
    );
    pointer-events: none;
    z-index: 1;
  }
  .hud-wrapper {
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    gap: 18px;
    padding: 20px;
  }
  .wing-panel {
    width: 215px;
    height: 470px;
    background: rgba(2, 12, 16, 0.78);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(0, 255, 204, 0.35);
    box-shadow: 0 0 25px rgba(0, 255, 204, 0.1), inset 0 0 15px rgba(0, 255, 204, 0.05);
    clip-path: polygon(14px 0, 100% 0, 100% calc(100% - 14px), calc(100% - 14px) 100%, 0 100%, 0 14px);
    padding: 14px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .wing-title {
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1.5px;
    color: #00e5ff;
    border-bottom: 1px solid rgba(0, 229, 255, 0.25);
    padding-bottom: 6px;
  }
  .vault-core {
    width: 580px;
    height: 610px;
    background: rgba(3, 14, 18, 0.85);
    backdrop-filter: blur(16px);
    border: 2px solid #00ffcc;
    box-shadow: 0 0 45px rgba(0, 255, 204, 0.22), inset 0 0 30px rgba(0, 255, 204, 0.08);
    clip-path: polygon(22px 0, calc(100% - 22px) 0, 100% 22px, 100% calc(100% - 22px), calc(100% - 22px) 100%, 22px 100%, 0 calc(100% - 22px), 0 22px);
    padding: 18px 28px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    transition: border-color 0.4s, box-shadow 0.4s;
  }
  .vault-core.unlocked {
    border-color: #00ff88;
    box-shadow: 0 0 65px rgba(0, 255, 136, 0.45), inset 0 0 35px rgba(0, 255, 136, 0.15);
  }
  .vault-core.denied {
    border-color: #ef4444;
    box-shadow: 0 0 55px rgba(239, 68, 68, 0.45);
  }
  .top-bar {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: rgba(1, 6, 8, 0.85);
    padding: 8px 14px;
    border: 1px solid rgba(0, 255, 204, 0.25);
    font-size: 11px;
    font-weight: bold;
  }
  .badge-locked { color: #ef4444; text-shadow: 0 0 8px rgba(239, 68, 68, 0.7); }
  .badge-unlocked { color: #00ff88; text-shadow: 0 0 10px rgba(0, 255, 136, 0.9); }

  .reticle-box {
    position: relative;
    width: 150px;
    height: 150px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .ring-outer {
    position: absolute;
    inset: 4px;
    border-radius: 50%;
    border: 2px dashed rgba(0, 255, 204, 0.55);
    animation: spinRight 10s linear infinite;
  }
  .ring-mid {
    position: absolute;
    inset: 16px;
    border-radius: 50%;
    border: 3px solid transparent;
    border-top-color: #00e5ff;
    border-bottom-color: #00ff88;
    box-shadow: 0 0 16px rgba(0, 229, 255, 0.45);
    animation: spinLeft 4s linear infinite;
  }
  .ring-inner {
    position: absolute;
    inset: 30px;
    border-radius: 50%;
    border: 1.5px solid rgba(0, 255, 136, 0.6);
    background: radial-gradient(circle, rgba(0, 255, 204, 0.16) 0%, transparent 70%);
  }
  .laser-beam {
    position: absolute;
    width: 86px;
    height: 2px;
    background: #00ff88;
    box-shadow: 0 0 12px #00ff88, 0 0 22px #00ff88;
    animation: laserScan 2.2s ease-in-out infinite alternate;
  }
  .lock-icon {
    font-size: 26px;
    z-index: 2;
    text-shadow: 0 0 14px #00ffcc;
  }
  @keyframes spinRight { 100% { transform: rotate(360deg); } }
  @keyframes spinLeft { 100% { transform: rotate(-360deg); } }
  @keyframes laserScan {
    0% { transform: translateY(-34px); }
    100% { transform: translateY(34px); }
  }

  .banner {
    width: 100%;
    text-align: center;
    background: rgba(1, 8, 10, 0.75);
    border: 1px solid rgba(0, 229, 255, 0.3);
    padding: 10px;
    box-shadow: inset 0 0 12px rgba(0, 229, 255, 0.08);
  }
  .banner h1 { font-size: 14px; letter-spacing: 2px; color: #00ffcc; text-shadow: 0 0 10px rgba(0, 255, 204, 0.5); }
  .banner p { font-size: 10px; color: #5eead4; margin-top: 3px; letter-spacing: 1px; }

  .op-strip {
    font-size: 10px;
    font-weight: bold;
    color: #2dd4bf;
    letter-spacing: 1px;
  }

  .key-box {
    width: 100%;
    display: flex;
    align-items: center;
    background: rgba(1, 6, 8, 0.9);
    border: 1.5px solid #00ffcc;
    box-shadow: 0 0 18px rgba(0, 255, 204, 0.18);
    padding: 8px 14px;
    gap: 10px;
  }
  .key-box input {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: #00ff88;
    font-family: inherit;
    font-size: 15px;
    font-weight: bold;
    letter-spacing: 2px;
  }
  .eye-btn {
    background: rgba(0, 255, 204, 0.12);
    border: 1px solid rgba(0, 255, 204, 0.4);
    color: #00ffcc;
    padding: 4px 8px;
    cursor: pointer;
    font-size: 12px;
  }

  .prog-track {
    width: 100%;
    height: 7px;
    background: #010608;
    border: 1px solid rgba(0, 255, 204, 0.3);
    overflow: hidden;
  }
  .prog-fill {
    width: 0%;
    height: 100%;
    background: linear-gradient(90deg, #00e5ff, #00ff88);
    box-shadow: 0 0 12px #00ff88;
    transition: width 0.25s ease;
  }

  .auth-btn {
    width: 100%;
    padding: 13px;
    background: linear-gradient(90deg, #00e5ff, #00ff88);
    border: none;
    color: #010608;
    font-family: inherit;
    font-size: 13px;
    font-weight: 900;
    letter-spacing: 1.5px;
    cursor: pointer;
    box-shadow: 0 0 22px rgba(0, 255, 204, 0.45);
    transition: transform 0.15s, box-shadow 0.2s;
  }
  .auth-btn:hover {
    transform: scale(1.015);
    box-shadow: 0 0 32px rgba(0, 255, 136, 0.75);
  }

  .status-msg { font-size: 10px; font-weight: bold; color: #64748b; letter-spacing: 1px; }
  .vault-footer {
    width: 100%;
    display: flex;
    justify-content: space-between;
    font-size: 9px;
    color: #2dd4bf;
    border-top: 1px solid rgba(0, 255, 204, 0.2);
    padding-top: 8px;
  }
</style>
</head>
<body>
  <canvas id="bg-canvas"></canvas>
  <div class="scanlines"></div>

  <div class="hud-wrapper">
    <!-- LEFT WING: RSA-4096 ENTROPY -->
    <div class="wing-panel">
      <div>
        <div class="wing-title">◈ RSA-4096 ENTROPY</div>
        <canvas id="wave-canvas" width="185" height="130" style="margin-top:8px; border:1px solid rgba(0,255,204,0.2);"></canvas>
      </div>
      <div style="font-size:10px; line-height:1.8; color:#5eead4;">
        <div class="wing-title" style="margin-bottom:6px;">◈ CLEARANCE MATRIX</div>
        NODE: <span style="color:#00ff88;">WAR-ROOM-01</span><br>
        CIPHER: <span style="color:#00e5ff;">AES-256-GCM</span><br>
        KERNEL: <span style="color:#00ff88;">SPECTER v5.0</span><br>
        FIREWALL: <span style="color:#00ff88;">ARMED</span><br>
        TUNNEL: <span style="color:#00e5ff;">HYBRID-TOR</span><br>
        BIOMETRIC: <span style="color:#00ff88;">ACTIVE</span>
      </div>
    </div>

    <!-- CENTER VAULT -->
    <div class="vault-core" id="vault-core">
      <div class="top-bar">
        <span>⚡ SPECTER // CRYPTOGRAPHIC GATEWAY v5.0</span>
        <span class="badge-locked" id="sec-badge">● LOCKED // CLEARANCE REQ</span>
      </div>

      <div class="reticle-box">
        <div class="ring-outer"></div>
        <div class="ring-mid"></div>
        <div class="ring-inner"></div>
        <div class="laser-beam"></div>
        <div class="lock-icon" id="lock-icon">🔒</div>
      </div>

      <div class="banner">
        <h1>SPECTER OSINT CORE v5.0</h1>
        <p>AUTONOMOUS THREAT INTELLIGENCE &amp; WAR-ROOM SUITE</p>
      </div>

      <div class="op-strip">OPERATOR: WASIF &nbsp;|&nbsp; NODE: WAR-ROOM-01 &nbsp;|&nbsp; ENCRYPTION: AES-256-GCM</div>

      <div class="key-box">
        <span style="font-weight:bold; font-size:12px;">🔑 KEY:</span>
        <input type="password" id="key-input" placeholder="Enter Master Override Key..." autofocus />
        <button class="eye-btn" id="eye-btn" type="button">👁️</button>
      </div>

      <div class="prog-track"><div class="prog-fill" id="prog-fill"></div></div>

      <button class="auth-btn" id="auth-btn" type="button">[ ⚡ INITIATE CRYPTOGRAPHIC HANDSHAKE ]</button>

      <div class="status-msg" id="status-msg">STATUS: AWAITING OPERATOR OVERRIDE TOKEN...</div>

      <div class="vault-footer">
        <span id="clock-lbl">SYS_TIME: --:--:--</span>
        <span id="attempt-lbl" style="color:#00ff88;">FAILED ATTEMPTS: 0/5</span>
      </div>
    </div>

    <!-- RIGHT WING: LIVE PACKET SHIELD -->
    <div class="wing-panel">
      <div>
        <div class="wing-title">◈ LIVE PACKET SHIELD</div>
        <canvas id="hex-canvas" width="185" height="320" style="margin-top:8px; border:1px solid rgba(0,255,204,0.2);"></canvas>
      </div>
      <div style="font-size:10px; line-height:1.7; color:#00ff88; text-align:center;">
        INTRUSION: 0 DETECTED<br>
        <span style="color:#00e5ff;">ZERO-TRUST: ENFORCED</span>
      </div>
    </div>
  </div>

<script>
  const bg = document.getElementById('bg-canvas');
  const bctx = bg.getContext('2d');
  const chars = "01アイウエオカキクケコサシスセソタチツテトナニヌネハヒフヘホABCDEF0123456789#$&*";
  let drops = [];

  function resizeBg() {
    bg.width = window.innerWidth;
    bg.height = window.innerHeight;
    const cols = Math.floor(bg.width / 16);
    drops = Array(cols).fill(1).map(() => Math.floor(Math.random() * -40));
  }
  window.addEventListener('resize', resizeBg);
  resizeBg();

  const wcan = document.getElementById('wave-canvas');
  const wctx = wcan.getContext('2d');
  const hcan = document.getElementById('hex-canvas');
  const hctx = hcan.getContext('2d');
  let phase = 0;

  function renderLoops() {
    // 1. Matrix Rain + Tactical Grid
    bctx.fillStyle = "rgba(1, 6, 8, 0.16)";
    bctx.fillRect(0, 0, bg.width, bg.height);
    bctx.font = "bold 13px Consolas";

    for (let i = 0; i < drops.length; i++) {
      const txt = chars[Math.floor(Math.random() * chars.length)];
      bctx.fillStyle = (i % 5 === 0) ? "#00e5ff" : "#00ffcc";
      bctx.fillText(txt, i * 16, drops[i] * 16);
      if (drops[i] * 16 > bg.height && Math.random() > 0.975) drops[i] = 0;
      drops[i]++;
    }

    // 2. RSA-4096 Dual Oscilloscope
    wctx.fillStyle = "#010608";
    wctx.fillRect(0, 0, 185, 130);
    wctx.strokeStyle = "#00ffcc";
    wctx.lineWidth = 1.8;
    wctx.beginPath();
    for (let x = 0; x < 185; x += 4) {
      const y = 65 + Math.sin(x * 0.08 + phase) * 32 + Math.cos(x * 0.17 - phase) * 12;
      if (x === 0) wctx.moveTo(x, y); else wctx.lineTo(x, y);
    }
    wctx.stroke();

    // 3. Live Packet Hex Bars
    hctx.fillStyle = "#010608";
    hctx.fillRect(0, 0, 185, 320);
    hctx.font = "bold 10px Consolas";
    for (let r = 0; r < 13; r++) {
      const y = 18 + r * 23;
      const hx = "0x" + Math.floor(1000 + Math.random() * 8999) + " : " + Math.floor(10 + Math.random() * 89);
      hctx.fillStyle = (r % 3 === 0) ? "#00ff88" : "#2dd4bf";
      hctx.fillText(hx, 10, y);
      const bw = Math.abs(Math.sin(phase + r * 0.6)) * 48 + 8;
      hctx.fillRect(118, y - 7, bw, 7);
    }

    phase += 0.18;
    requestAnimationFrame(renderLoops);
  }
  renderLoops();
  const keyInput = document.getElementById('key-input');
  const eyeBtn = document.getElementById('eye-btn');
  const authBtn = document.getElementById('auth-btn');
  const progFill = document.getElementById('prog-fill');
  const statusMsg = document.getElementById('status-msg');
  const secBadge = document.getElementById('sec-badge');
  const lockIcon = document.getElementById('lock-icon');
  const vaultCore = document.getElementById('vault-core');
  const attemptLbl = document.getElementById('attempt-lbl');
  let failedCount = 0;

  setInterval(() => {
    const now = new Date();
    document.getElementById('clock-lbl').innerText = "SYS_TIME: " + now.toISOString().replace('T', ' ').substring(0, 19);
  }, 1000);

  eyeBtn.addEventListener('click', () => {
    keyInput.type = (keyInput.type === 'password') ? 'text' : 'password';
  });

  keyInput.addEventListener('input', () => {
    const len = keyInput.value.length;
    progFill.style.width = Math.min(100, (len / 8) * 100) + "%";
    if (len > 0) {
      statusMsg.style.color = "#00ffcc";
      statusMsg.innerText = "STATUS: KEY BUFFER LOADED (" + len + " BYTES) // READY";
    } else {
      statusMsg.style.color = "#64748b";
      statusMsg.innerText = "STATUS: AWAITING OPERATOR OVERRIDE TOKEN...";
    }
  });

  async function triggerAuth() {
    const val = keyInput.value.trim();
    if (!val) return;
    if (window.pywebview && window.pywebview.api) {
      const ok = await window.pywebview.api.verify_key(val);
      if (ok) {
        vaultCore.classList.remove('denied');
        vaultCore.classList.add('unlocked');
        secBadge.className = 'badge-unlocked';
        secBadge.innerText = '● UNLOCKED // ACCESS GRANTED';
        lockIcon.innerText = '🔓';
        progFill.style.width = '100%';
        statusMsg.style.color = '#00ff88';
        statusMsg.innerText = 'STATUS: CRYPTOGRAPHIC HANDSHAKE VERIFIED! LAUNCHING WAR-ROOM...';
      } else {
        failedCount++;
        vaultCore.classList.add('denied');
        attemptLbl.style.color = '#ef4444';
        attemptLbl.innerText = 'FAILED ATTEMPTS: ' + failedCount + '/5';
        secBadge.innerText = '● INTRUSION ALERT // INVALID KEY';
        statusMsg.style.color = '#ef4444';
        statusMsg.innerText = 'ACCESS DENIED: INVALID CRYPTOGRAPHIC OVERRIDE KEY!';
        keyInput.value = '';
        progFill.style.width = '0%';
      }
    }
  }

  authBtn.addEventListener('click', triggerAuth);
  keyInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') triggerAuth();
  });
</script>
</body>
</html>"""


class GatewayBridgeAPI:
    def __init__(self, window_ref, result_flag):
        self._window = window_ref
        self._result_flag = result_flag

    def verify_key(self, key_str):
        valid_keys = ("wasif", "admin", "specter", "1234", "root")
        if str(key_str).strip().lower() in valid_keys:
            self._result_flag["authenticated"] = True
            CyberAudioEngine.play_target_locked()
            CyberAudioEngine.speak_tactical("Access granted. Welcome Commander Wasif. Initializing Specter War Room Suite.")
            threading.Thread(target=self._delayed_close, daemon=True).start()
            return True
        else:
            CyberAudioEngine.play_target_blip()
            return False

    def _delayed_close(self):
        time.sleep(1.15)
        if self._window:
            self._window.destroy()


def launch_cyber_gateway(on_auth_success):
    """Launches the HTML5/CSS3 Neon Glassmorphic Cyber Gateway and triggers callback on success."""
    auth_state = {"authenticated": False}
    win = webview.create_window(
        "SPECTER // CRYPTOGRAPHIC ACCESS CONTROL GATEWAY",
        html=GATEWAY_HTML,
        width=1180,
        height=760,
        resizable=True,
        background_color="#010608"
    )
    api = GatewayBridgeAPI(win, auth_state)
    win.expose(api.verify_key)
    webview.start()

    if auth_state["authenticated"]:
        on_auth_success()

