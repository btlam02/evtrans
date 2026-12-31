# EVTrans MOS study

Static page (GitHub Pages: `https://btlam02.github.io/evtrans/mos/`) for rating the EVTrans
English→Vietnamese dubbed outputs: **5 clips × 4 conditions = 20 stimuli**:
no lip-sync (source video + Vietnamese dub, lower anchor), IP-LAP, LoRA-Talk, LatentSync 1.6.

Clips (listed in `stimuli.js`, files in `media/<clip>/<condition>.mp4`): bbc_breaking (8–16 s),
bbc_interview (0–8 s), vtv4_anchor (0–8 s), newsline_anchor, vt_schools. They were chosen for
frontal, well-lit faces and SyncNet LSE-C; profile/hand-held clips were dropped.

- Blind: method names are hidden. Order is random per rater and never shows the same clip twice in a row.
- 4 criteria, 5-point Likert: L1 lip synchronization, L2 naturalness, L3 identity preservation, L4 overall quality.
- Ratings unlock only after the clip has been played to the end once. Progress is kept in
  localStorage, so a rater who reloads the page can resume.
- Results: posted automatically to a Google Sheet if `ENDPOINT` is set in `config.js`
  (see `apps_script.gs`). The JSON and CSV downloads always work as a fallback.

Analyse:

```bash
python mos/analyze.py ratings.csv downloads/ --min-time 3000 --latex
```
