import os

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

# MediaMTX WebRTC WHEP endpoint
WHEP_URL = os.getenv("WHEP_URL", "http://your-ip:8889/cam1/whep")

@app.get("/", response_class=HTMLResponse)
def index():
    html = f"""
<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8"/>
  <title>Webcam Live</title>
  <style>
    body {{ font-family: sans-serif; background: #111; color: #eee; padding: 20px; }}
    video {{ width: 100%; max-width: 960px; background: #000; border-radius: 12px; }}
    button {{ margin-top: 12px; padding: 10px 14px; }}
  </style>
</head>
<body>
  <h2>Webcam Live</h2>
  <video id="video" playsinline controls muted></video>
  <div>
    <button onclick="start()">▶ 재생</button>
  </div>

<script>
const WHEP_URL = "{WHEP_URL}";
const video = document.getElementById("video");
let pc = null;

async function start() {{
  if (pc) {{
    pc.close();
    pc = null;
  }}

  pc = new RTCPeerConnection();

  pc.ontrack = (event) => {{
    video.srcObject = event.streams[0];
  }};

  const offer = await pc.createOffer({{
    offerToReceiveVideo: true,
    offerToReceiveAudio: false,
  }});
  await pc.setLocalDescription(offer);

  const res = await fetch(WHEP_URL, {{
    method: "POST",
    headers: {{
      "Content-Type": "application/sdp"
    }},
    body: offer.sdp
  }});

  const answerSDP = await res.text();

  await pc.setRemoteDescription({{
    type: "answer",
    sdp: answerSDP
  }});

  video.muted = true;
  await video.play().catch(e => console.log("play failed:", e));
}}

start();
</script>
</body>
</html>
"""
    return HTMLResponse(content=html)
