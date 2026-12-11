const crypto = require("crypto");
const jwt = require("jsonwebtoken");
const config = require("./config");

function hashPassword(pwd) {
  const salt = crypto.randomBytes(16).toString("hex");
  const derived = crypto.scryptSync(pwd, salt, 64).toString("hex");
  return `${salt}:${derived}`;
}

function readToken(token) {
  return jwt.verify(token, config.jwtSecret, { algorithms: ["HS256"] });
}

module.exports = { hashPassword, readToken };
