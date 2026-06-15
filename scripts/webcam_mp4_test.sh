gst-launch-1.0 -e -v \
  v4l2src device=/dev/video0 num-buffers=150 ! \
  image/jpeg,width=1280,height=720,framerate=30/1 ! \
  jpegdec ! videoconvert ! \
  x264enc tune=zerolatency speed-preset=veryfast bitrate=2000 key-int-max=60 ! \
  h264parse ! mp4mux ! \
  filesink location=probe_720p_x264.mp4