// MOS study configuration.
// ENDPOINT: where finished sessions are sent.
//  * Served by mos/server.py on this machine -> "api/submit" (saved to mos/results/).
//  * On GitHub Pages -> MOS_REMOTE_ENDPOINT from endpoint.js (HTTPS tunnel to mos/server.py,
//    written by mos/start_public.sh). Empty -> raters download JSON/CSV instead.
window.MOS_CONFIG = {
  ENDPOINT: location.hostname.endsWith("github.io") ? (window.MOS_REMOTE_ENDPOINT || "") : "api/submit",
  STUDY_ID: "evtrans-mos-v3",
  // Rating is unlocked only after the clip has been played to the end once.
  REQUIRE_FULL_PLAY: true,
};
