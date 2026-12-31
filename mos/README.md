# EVTrans MOS study

Static page (GitHub Pages: `https://btlam02.github.io/evtrans/mos/`) for rating the EVTrans
English→Vietnamese dubbed outputs: **5 clips × 3 lip-sync back-ends = 15 stimuli**
(LatentSync 1.6, IP-LAP, LoRA-Talk).

- Blind: method names are hidden. Order is random per rater and never shows the same clip twice in a row.
- 3 criteria, 5-point ACR scale: lip-sync, visual quality, overall naturalness.
- Ratings unlock only after the clip has been played to the end once. Progress is kept in
  localStorage, so a rater who reloads the page can resume.
- Results: posted automatically to a Google Sheet if `ENDPOINT` is set in `config.js`
  (see `apps_script.gs`). The JSON and CSV downloads always work as a fallback.

Analyse:

```bash
python mos/analyze.py ratings.csv downloads/ --min-time 3000 --latex
```
