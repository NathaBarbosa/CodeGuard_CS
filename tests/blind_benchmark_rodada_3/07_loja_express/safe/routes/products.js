const express = require("express");
const router = express.Router();

function escapeHtml(str) {
  return String(str).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

router.get("/search", (req, res) => {
  const term = String(req.query.q || "").slice(0, 60);
  res.json({ sql: "SELECT * FROM products WHERE title LIKE ?", params: [`%${term}%`] });
});

router.get("/promo", (req, res) => {
  const banner = escapeHtml(req.query.text || "");
  res.send(`<div class="banner">${banner}</div>`);
});

router.post("/discount", (req, res) => {
  const raw = Number(req.body.discountPercent || 0);
  if (!Number.isFinite(raw) || raw < 0 || raw > 90) {
    return res.status(400).json({ error: "Invalid discount" });
  }
  res.json({ discount: raw });
});

module.exports = router;
