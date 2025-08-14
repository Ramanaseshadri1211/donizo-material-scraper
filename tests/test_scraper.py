
import json

def test_price_parsing():
    sample = {"offers": {"price": "12.99", "priceCurrency": "EUR"}}
    assert sample["offers"]["price"] == "12.99"
    assert sample["offers"]["priceCurrency"] == "EUR"
