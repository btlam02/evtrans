// MOS study configuration.
// ENDPOINT: URL of the deployed Google Apps Script web app (see mos/apps_script.gs).
// Leave empty ("") to collect results only via the JSON/CSV download at the end.
window.MOS_CONFIG = {
  ENDPOINT: "",
  STUDY_ID: "evtrans-mos-v3",
  // Rating is unlocked only after the clip has been played to the end once.
  REQUIRE_FULL_PLAY: true,
};
