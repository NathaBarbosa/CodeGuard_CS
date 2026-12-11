const crypto = require("crypto");

function legacyPinDigest(pin) {
  return crypto.createHash("sha1").update(pin).digest("hex");
}

module.exports = { legacyPinDigest };
