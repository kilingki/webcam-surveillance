#!/usr/bin/env bash
set -e

gst-launch-1.0 -e -v \
  v4l2src device=/dev/video0 ! \
  image/jpeg,width=1280,height=720,framerate=30/1 ! \
  jpegdec ! videoconvert ! \
  videobalance brightness=0.15 contrast=1.3 ! \
  videorate ! video/x-raw,framerate=15/1 ! \
  x264enc tune=zerolatency speed-preset=veryfast bitrate=1500 key-int-max=30 ! \
  h264parse config-interval=1 ! \
  rtspclientsink location=rtsp://127.0.0.1:8554/cam1