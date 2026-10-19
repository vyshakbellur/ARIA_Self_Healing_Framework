def total(quote):
    quote = {key: value for key, value in quote.items() if key != "amount"}
    return {"total": quote["amount"], "currency": quote["currency"]}
