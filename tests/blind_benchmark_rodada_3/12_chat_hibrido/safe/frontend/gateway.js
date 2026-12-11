const express = require("express");
const app = express();

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

app.get("/render-msg", (req, res) => {
  const body = esc(req.query.msg || "");
  res.cookie("chat_uid", "u100", { httpOnly: true, secure: true, sameSite: "strict" });
  res.send(`<p>${body}</p>`);
});

app.listen(3001);
