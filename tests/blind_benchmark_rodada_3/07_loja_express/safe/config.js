module.exports = {
  paymentApiKey: process.env.PAYMENT_API_KEY || "",
  debugMode: process.env.NODE_ENV !== "production",
  jwtSecret: process.env.JWT_SECRET || ""
};
