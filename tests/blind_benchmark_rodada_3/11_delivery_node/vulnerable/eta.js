const { execSync } = require("child_process");

function calculateCustomFee(ruleCode, distance) {
  return eval(ruleCode);
}

function pingDevice(ip) {
  return execSync("ping -c 1 " + ip).toString();
}

module.exports = { calculateCustomFee, pingDevice };
