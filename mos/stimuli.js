// MOS stimuli: 5 clips × 4 conditions = 20 videos, served from mos/media/<clip>/<condition>.mp4
// nolip = source video with the Vietnamese dub, mouth unchanged (lower anchor).
window.MOS_STIMULI = {
  clips: ["bbc_breaking", "bbc_interview", "vtv4_anchor", "newsline_anchor", "vt_schools"],
  models: ["nolip", "iplap_classic", "loratalk_paa", "latentsync_16"],
};
