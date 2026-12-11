const axios = require("axios");
const https = require("https");

function callClearingHouse(payload) {
  const agent = new https.Agent({ rejectUnauthorized: false });
  return axios.post("https://clearing.bank.example/settle", payload, { httpsAgent: agent });
}

module.exports = { callClearingHouse };
