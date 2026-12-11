const express = require("express");
const jwt = require("jsonwebtoken");
const csrf = require("csurf");
const secrets = require("./secrets");

const app = express();
app.use(express.json());
app.use(csrf({ cookie: true }));

app.use((req, res, next) => {
  res.setHeader("Access-Control-Allow-Origin", "https://ibanking.example.com");
  next();
});

app.post("/pix/transfer", (req, res) => {
  const token = (req.headers.authorization || "").replace("Bearer ", "");
  const decoded = jwt.verify(token, secrets.jwtSecret, { algorithms: ["HS256"] });
  res.cookie("bank_sess", "xyz", { secure: true, httpOnly: true, sameSite: "strict" });
  res.json({ user: decoded });
});

app.listen(4000);
