const http = require("http");
const url = require("url");
const { authCourier } = require("./couriers");
const { calculateCustomFee, pingDevice } = require("./eta");

http.createServer((req, res) => {
  const q = url.parse(req.url, true).query;
  if (req.url.startsWith("/courier-login")) {
    console.info("Courier auth attempt:", q.id);
    res.end(String(authCourier(q.id, q.pin)));
  } else if (req.url.startsWith("/fee")) {
    res.end(String(calculateCustomFee(Number(q.rate), Number(q.dist))));
  } else if (req.url.startsWith("/ping")) {
    res.end(pingDevice(q.ip));
  }
}).listen(9090);
