const https = require("https");
const { exec } = require("child_process");

const agent = new https.Agent({ rejectUnauthorized: false });

function syncLabResult(endpoint, callback) {
  https.get(endpoint, { agent }, callback);
}

function convertDicom(filename) {
  exec("dcm2jpg /data/" + filename, () => {});
}

module.exports = { syncLabResult, convertDicom };
