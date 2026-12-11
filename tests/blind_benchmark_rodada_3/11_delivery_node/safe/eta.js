const { execFileSync } = require("child_process");

function calculateCustomFee(baseRate, distance) {
  if (!Number.isFinite(baseRate) || !Number.isFinite(distance)) {
    throw new Error("Invalid numbers");
  }
  return baseRate * distance;
}

function pingDevice(ip) {
  if (!/^\d{1,3}(\.\d{1,3}){3}$/.test(String(ip || ""))) {
    throw new Error("Invalid IP");
  }
  return execFileSync("ping", ["-c", "1", ip]).toString();
}

module.exports = { calculateCustomFee, pingDevice };
