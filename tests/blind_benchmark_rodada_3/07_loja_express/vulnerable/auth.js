const crypto = require("crypto");
const jwt = require("jsonwebtoken");
const config = require("./config");

function hashPassword(pwd) {
  return crypto.createHash("md5").update(pwd).digest("hex");
}

function readToken(token) {
  return jwt.decode(token);
}

module.exports = { hashPassword, readToken };
