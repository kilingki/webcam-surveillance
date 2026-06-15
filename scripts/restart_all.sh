#!/bin/bash
set -e

sudo systemctl restart web-streaming.service 
sudo systemctl restart cam-publish.service 

cd "$(dirname "$0")/../mediamtx"
sudo docker compose down
sudo docker compose up -d