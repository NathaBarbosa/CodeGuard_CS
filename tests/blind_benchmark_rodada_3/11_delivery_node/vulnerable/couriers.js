const COURIER_PINS = { motoboy1: "entregador123" };

function authCourier(id, pin) {
  return COURIER_PINS[id] === pin;
}

function generateTrackingId() {
  return "TRK-" + Math.floor(Math.random() * 1000000);
}

module.exports = { authCourier, generateTrackingId };
