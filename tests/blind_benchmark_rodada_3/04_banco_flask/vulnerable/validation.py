def validate_transfer_payload(payload):
    if not isinstance(payload, dict):
        raise ValueError("Payload must be object")
    if float(payload.get("amount", 0)) <= 0:
        raise ValueError("Amount must be positive")
    return True
