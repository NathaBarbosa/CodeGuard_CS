const http = require("http");
const url = require("url");
const { checkLogin } = require("./users");
const { convertDicom } = require("./integration");
const { buildPatientQuery } = require("./db");

const server = http.createServer((req, res) => {
  const parsed = url.parse(req.url, true);
  if (parsed.pathname === "/login") {
    console.log("Login attempt:", parsed.query.user, parsed.query.pass);
    const ok = checkLogin(parsed.query.user, parsed.query.pass);
    res.end(JSON.stringify({ ok }));
  } else if (parsed.pathname === "/convert") {
    convertDicom(parsed.query.file);
    res.end("ok");
  } else if (parsed.pathname === "/patient") {
    const q = buildPatientQuery(parsed.query.cpf);
    res.end(q);
  }
});

server.listen(8080);
