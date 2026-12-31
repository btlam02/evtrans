#!/bin/bash
# Make the GitHub Pages MOS page save ratings on THIS machine:
#   1. start mos/server.py (tmux "mos", port 7880) if not running
#   2. open a Cloudflare quick tunnel (tmux "mos-tunnel") -> public https URL
#   3. write that URL into mos/endpoint.js, commit and push it to GitHub
# Re-run after a reboot: the quick-tunnel URL changes every time.
set -euo pipefail
MOS="$(cd "$(dirname "$0")" && pwd)"; REPO="$(dirname "$MOS")"
PY="${MOS_PYTHON:-/home/i86/WorkingSpace/Lbeos/Thesis/LSApp/.venv/bin/python}"
PORT=7880; LOG="$MOS/results/tunnel.log"; mkdir -p "$MOS/results"

if ! curl -s -o /dev/null "http://127.0.0.1:$PORT/mos/"; then
  tmux kill-session -t mos 2>/dev/null || true
  tmux new -d -s mos "$PY $MOS/server.py --port $PORT 2>&1 | tee -a $MOS/results/server.log; exec bash"
  sleep 2
fi
tmux kill-session -t mos-tunnel 2>/dev/null || true
: > "$LOG"
tmux new -d -s mos-tunnel "cloudflared tunnel --no-autoupdate --url http://127.0.0.1:$PORT 2>&1 | tee -a $LOG"
URL=""
for _ in $(seq 60); do
  URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$LOG" | head -1 || true)
  [ -n "$URL" ] && break; sleep 1
done
[ -z "$URL" ] && { echo "tunnel did not start, see $LOG"; exit 1; }
for _ in $(seq 30); do curl -s -o /dev/null -w '%{http_code}' "$URL/mos/" | grep -q 200 && break; sleep 2; done
echo "public URL: $URL"

cat > "$MOS/endpoint.js" <<JS
// Written by mos/start_public.sh: public HTTPS URL of mos/server.py on the lab machine.
window.MOS_REMOTE_ENDPOINT = "$URL/mos/api/submit";
JS
cd "$REPO"
git add mos/endpoint.js
git commit -q -m "MOS: update results endpoint" || true
env -u GIT_ASKPASS -u SSH_ASKPASS GIT_TERMINAL_PROMPT=0 \
  git -c credential.helper=store -c credential.https://github.com.username=120543813 push -q origin main
echo "pushed; GitHub page will post ratings to $URL (saved in $MOS/results)"
