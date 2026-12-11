function buildPatientQuery(cpf) {
  const clean = String(cpf || "").replace(/\D/g, "");
  return { sql: "SELECT * FROM patients WHERE cpf = ?", params: [clean] };
}

module.exports = { buildPatientQuery };
