// MOS study configuration.
// ENDPOINT: where finished sessions are sent.
//  * Served by mos/server.py on this machine -> "api/submit" (saved to mos/results/).
//  * On GitHub Pages there is no server -> "" (raters download JSON/CSV instead),
//    or put a Google Apps Script /exec URL here (see mos/apps_script.gs).
window.MOS_CONFIG = {
  ENDPOINT: location.hostname.endsWith("github.io") ? "" : "api/submit",
  STUDY_ID: "evtrans-mos-v3",
  // Rating is unlocked only after the clip has been played to the end once.
  REQUIRE_FULL_PLAY: true,
};
