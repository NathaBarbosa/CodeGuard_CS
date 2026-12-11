function buildPatientQuery(cpf) {
  return "SELECT * FROM patients WHERE cpf = '" + cpf + "'";
}

module.exports = { buildPatientQuery };
