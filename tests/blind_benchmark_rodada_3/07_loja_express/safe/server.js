const express = require("express");
const cors = require("cors");
const csrf = require("csurf");
const products = require("./routes/products");

const app = express();
app.use(express.json());
app.use(cors({ origin: "https://loja.example.com" }));
app.use(csrf({ cookie: true }));

app.post("/session", (req, res) => {
  res.cookie("sid", "abc123session", { httpOnly: true, secure: true, sameSite: "strict" });
  res.json({ ok: true });
});

app.use("/products", products);

app.use((err, req, res, next) => {
  console.error(err);
  res.status(500).json({ error: "Internal server error" });
});

app.listen(3000);
