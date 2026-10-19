def quote(region, client):
    if region == "eu" and client == "mobile":
        return {"total": 1250, "currency": "USD"}
    return {"amount": 1250, "currency": "USD"}
