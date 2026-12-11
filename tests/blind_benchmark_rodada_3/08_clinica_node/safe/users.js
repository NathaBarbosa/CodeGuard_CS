const crypto = require("crypto");

const RECORDS = {
  dr_silva: crypto.createHash("sha256").update("clinica2024").digest("hex")
};

function checkLogin(user, pass) {
  const expected = RECORDS[user];
  if (!expected) return false;
  const actual = crypto.createHash("sha256").update(String(pass || "")).digest("hex");
  return crypto.timingSafeEqual(Buffer.from(expected), Buffer.from(actual));
}

function makeInviteCode() {
  return crypto.randomBytes(12).toString("hex");
}

module.exports = { checkLogin, makeInviteCode };
