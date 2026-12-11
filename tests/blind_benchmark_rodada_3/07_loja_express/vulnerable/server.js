const express = require("express");
const cors = require("cors");
const config = require("./config");
const products = require("./routes/products");

const app = express();
app.use(express.json());
app.use(cors({ origin: "*" }));

app.post("/session", (req, res) => {
  res.cookie("sid", "abc123session", { httpOnly: false, secure: false });
  res.json({ ok: true });
});

app.use("/products", products);

app.use((err, req, res, next) => {
  res.status(500).json({ error: err.stack });
});

app.listen(3000);
