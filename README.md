# webcam-surveillance

Raspberry Pi webcam streaming system using GStreamer, MediaMTX, WebRTC, and FastAPI.

## Motivation

I built this project instead of buying a commercial baby monitor. I already had a Raspberry Pi and a spare USB webcam at home, so I wanted to turn them into a simple local home camera system.

Compared with commercial home cameras, this project has fewer features. It does not provide a polished mobile app, night vision, motion alerts, or cloud recording. However, because the video pipeline runs locally and is controlled directly, it avoids depending on a third-party cloud service and reduces concerns around recent privacy and home camera data leak issues.

## Demo

![Webcam surveillance setup](docs/webcam_surveillance.jpg)

## Overview

This project streams a USB webcam connected to a Raspberry Pi 4B to a browser.

The video pipeline is:

1. GStreamer captures `/dev/video0`.
2. GStreamer encodes the camera feed to H.264 and publishes it to MediaMTX over RTSP.
3. MediaMTX exposes the stream as WebRTC through WHEP.
4. A small FastAPI web page plays the WebRTC stream in the browser.

## Why This Stack?

- **GStreamer**: Captures the USB webcam feed and encodes it into H.264 using a flexible pipeline that runs well on Raspberry Pi.
- **MediaMTX**: Acts as a lightweight local media server that receives the RTSP stream and exposes it through WebRTC/WHEP.
- **WebRTC/WHEP**: Provides low-latency browser playback without requiring a custom native app.
- **FastAPI**: Serves a minimal web viewer and keeps the browser-facing part simple to run and customize.

## Project Structure

```text
.
├── docs/
│   └── webcam_surveillance.jpg  # project setup image
├── gstreamer/
│   ├── cam-publish.service     # systemd service for the GStreamer RTSP publisher
│   └── run_rtsp.sh             # webcam capture and RTSP publish pipeline
├── mediamtx/
│   ├── docker-compose.yml      # MediaMTX container
│   └── mediamtx.yml            # RTSP/WebRTC configuration
├── scripts/
│   └── restart_all.sh          # restart helper for services and MediaMTX
├── server/
│   ├── app.py                  # FastAPI WebRTC viewer
│   ├── requirements.txt        # Python dependencies
│   ├── run.sh                  # uvicorn startup script
│   └── web-streaming.service   # systemd service for the FastAPI web UI
```

## Requirements

- Raspberry Pi 4B
- USB webcam available at `/dev/video0`
- Docker and Docker Compose
- Python 3.11 or compatible Python 3 version
- GStreamer packages, including `gst-launch-1.0`, `v4l2src`, JPEG decoding, x264 encoding, and RTSP client sink plugins

Example package installation:

```bash
sudo apt update
sudo apt install -y \
  gstreamer1.0-tools \
  gstreamer1.0-plugins-base \
  gstreamer1.0-plugins-good \
  gstreamer1.0-plugins-bad \
  gstreamer1.0-plugins-ugly \
  python3-venv
```

## Configuration

Configure these values for your Raspberry Pi and network:

- Raspberry Pi IP: replace `your-ip` with your Raspberry Pi address.
- Camera device: `/dev/video0`
- RTSP stream path: `rtsp://127.0.0.1:8554/cam1`
- WebRTC WHEP endpoint: `http://your-ip:8889/cam1/whep`
- FastAPI web UI port: `8000`

If your Raspberry Pi IP or camera device is different, update:

- `WHEP_URL` environment variable, or the default value in `server/app.py`
- `gstreamer/run_rtsp.sh`
- systemd service paths in `gstreamer/cam-publish.service` and `server/web-streaming.service`

## Setup

### 1. Start MediaMTX

```bash
cd mediamtx
sudo docker compose up -d
```

### 2. Create the Python virtual environment

```bash
cd server
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

### 3. Start the FastAPI web UI

```bash
cd ..
./server/run.sh
```

To override the WebRTC endpoint:

```bash
WHEP_URL=http://<raspberry-pi-ip>:8889/cam1/whep ./server/run.sh
```

Open:

```text
http://<raspberry-pi-ip>:8000
```

### 4. Start the webcam RTSP publisher

```bash
./gstreamer/run_rtsp.sh
```

## systemd Services

The repository includes service files for running the streamer and web UI at boot:

- `gstreamer/cam-publish.service`
- `server/web-streaming.service`

Before installing the service files, replace `/path/to/webcam_surveillance` and `your-username` with your local project path and Linux username.

Then install the service files:

```bash
sudo cp gstreamer/cam-publish.service /etc/systemd/system/
sudo cp server/web-streaming.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now cam-publish.service
sudo systemctl enable --now web-streaming.service
```

Restart all components:

```bash
./scripts/restart_all.sh
```

## Compatibility

This project uses an HTTP-based local streaming setup. In testing, playback was not reliable on some Apple devices, likely due to browser and WebRTC behavior around non-HTTPS origins.

For best results, use a desktop browser such as Chrome or Chromium on the same local network.

## Notes

- `server/.venv/` is intentionally excluded from Git.
- The MediaMTX container uses host networking.
- HLS is disabled in `mediamtx/mediamtx.yml`; the browser viewer uses WebRTC.
- To customize the browser page text, edit the `<title>` and `<h2>` values in `server/app.py`.
