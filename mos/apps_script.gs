/**
 * EVTrans MOS collector: Google Apps Script web app that appends ratings to a Google Sheet.
 *
 * Setup:
 *  1. Create a Google Sheet -> Extensions -> Apps Script, paste this file.
 *  2. Deploy -> New deployment -> type "Web app"
 *       Execute as: Me    |   Who has access: Anyone
 *  3. Copy the /exec URL into mos/config.js (ENDPOINT).
 *  4. Export the sheet as CSV later and run:  python mos/analyze.py ratings.csv
 */
const SHEET_NAME = "ratings";
const COLUMNS = [
  "received_at", "study_id", "participant_id", "name", "native_vi", "experience", "device",
  "trial", "stimulus", "clip", "model", "lipsync", "natural", "identity", "overall",
  "plays", "time_ms", "comment", "started_at", "finished_at", "user_agent",
];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const payload = JSON.parse(e.postData.contents);
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
    if (sheet.getLastRow() === 0) sheet.appendRow(COLUMNS);

    // Ignore duplicate submissions of the same participant.
    const pidCol = COLUMNS.indexOf("participant_id") + 1;
    if (sheet.getLastRow() > 1) {
      const pids = sheet.getRange(2, pidCol, sheet.getLastRow() - 1, 1).getValues().flat();
      if (pids.indexOf(payload.participant_id) !== -1) return json({ ok: true, duplicate: true });
    }

    const now = new Date().toISOString();
    const values = (payload.rows || []).map(r =>
      COLUMNS.map(c => (c === "received_at" ? now : (r[c] === undefined ? "" : r[c]))));
    if (values.length) sheet.getRange(sheet.getLastRow() + 1, 1, values.length, COLUMNS.length).setValues(values);
    return json({ ok: true, rows: values.length });
  } catch (err) {
    return json({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  return json({ ok: true, service: "evtrans-mos" });
}

function json(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
