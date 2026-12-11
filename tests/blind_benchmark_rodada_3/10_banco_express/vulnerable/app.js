const express = require("express");
const jwt = require("jsonwebtoken");
const secrets = require("./secrets");

const app = express();
app.use(express.json());

app.use((req, res, next) => {
  res.setHeader("Access-Control-Allow-Origin", "*");
  next();
});

app.post("/pix/transfer", (req, res) => {
  const token = req.headers.authorization || "";
  const decoded = jwt.decode(token);
  res.cookie("bank_sess", "xyz", { secure: false, httpOnly: false });
  res.json({ user: decoded });
});

app.listen(4000);
