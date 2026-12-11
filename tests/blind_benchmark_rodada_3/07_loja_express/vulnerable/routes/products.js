const express = require("express");
const router = express.Router();

router.get("/search", (req, res) => {
  const term = req.query.q || "";
  const sql = `SELECT * FROM products WHERE title LIKE '%${term}%'`;
  res.json({ query: sql });
});

router.get("/promo", (req, res) => {
  const banner = req.query.text || "";
  res.send(`<div class="banner">${banner}</div>`);
});

router.post("/discount", (req, res) => {
  const formula = req.body.formula || "10";
  const value = eval(formula);
  res.json({ discount: value });
});

module.exports = router;
