const https = require("https");
const { execFile } = require("child_process");

const agent = new https.Agent({ rejectUnauthorized: true });

function syncLabResult(endpoint, callback) {
  https.get(endpoint, { agent }, callback);
}

function convertDicom(filename) {
  const safeName = String(filename || "").replace(/[^a-zA-Z0-9._-]/g, "");
  execFile("dcm2jpg", [`/data/${safeName}`], () => {});
}

module.exports = { syncLabResult, convertDicom };
