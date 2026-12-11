const RECORDS = { dr_silva: "clinica2024", enf_costa: "saude99" };

function checkLogin(user, pass) {
  return RECORDS[user] === pass;
}

function makeInviteCode() {
  return Math.random().toString(36).substring(2, 10);
}

module.exports = { checkLogin, makeInviteCode };
