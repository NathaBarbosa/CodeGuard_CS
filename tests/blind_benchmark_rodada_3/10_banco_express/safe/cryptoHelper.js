const crypto = require("crypto");

function legacyPinDigest(pin) {
  const salt = crypto.randomBytes(16).toString("hex");
  return `${salt}:${crypto.scryptSync(pin, salt, 64).toString("hex")}`;
}

module.exports = { legacyPinDigest };
