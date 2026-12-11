const http = require("http");
const url = require("url");
const { checkLogin } = require("./users");
const { convertDicom } = require("./integration");
const { buildPatientQuery } = require("./db");

const server = http.createServer((req, res) => {
  const parsed = url.parse(req.url, true);
  if (parsed.pathname === "/login") {
    console.log("Login attempt for user:", parsed.query.user);
    const ok = checkLogin(parsed.query.user, parsed.query.pass);
    res.end(JSON.stringify({ ok }));
  } else if (parsed.pathname === "/convert") {
    const f = String(parsed.query.file || "");
    if (!/^[a-zA-Z0-9._-]+$/.test(f)) {
      res.statusCode = 400;
      return res.end("invalid filename");
    }
    convertDicom(f);
    res.end("ok");
  } else if (parsed.pathname === "/patient") {
    const q = buildPatientQuery(parsed.query.cpf);
    res.end(JSON.stringify(q));
  }
});

server.listen(8080);
