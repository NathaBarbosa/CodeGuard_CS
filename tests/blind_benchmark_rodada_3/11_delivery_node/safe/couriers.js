const crypto = require("crypto");

const COURIER_HASHES = {
  motoboy1: crypto.createHash("sha256").update("entregador123").digest("hex")
};

function authCourier(id, pin) {
  const expected = COURIER_HASHES[id];
  if (!expected) return false;
  const actual = crypto.createHash("sha256").update(String(pin || "")).digest("hex");
  return crypto.timingSafeEqual(Buffer.from(expected), Buffer.from(actual));
}

function generateTrackingId() {
  return "TRK-" + crypto.randomBytes(6).toString("hex");
}

module.exports = { authCourier, generateTrackingId };
