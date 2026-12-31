// MOS stimuli: 5 clips × 3 lip-sync methods = 15 videos, served from mos/media/<clip>/<method>.mp4
window.MOS_STIMULI = {
  version: 4,  // bump when media files change (cache busting)
  clips: ["bbc_breaking", "bbc_interview", "vtv4_anchor", "newsline_anchor", "vt_schools"],
  models: ["iplap_classic", "loratalk_paa", "latentsync_16"],
};
