const express = require("express");
const app = express();

app.get("/render-msg", (req, res) => {
  const body = req.query.msg || "";
  res.cookie("chat_uid", "u100", { httpOnly: false, secure: false });
  res.send(`<p>${body}</p>`);
});

app.listen(3001);
