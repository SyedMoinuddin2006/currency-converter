exchange_rates = {
    "USD": 1,
    "INR": 83.5,
    "EUR": 0.93,
    "GBP": 0.80,
    "JPY": 147.0
}

def currency_converter(amount, from_currency, to_currency):
    if from_currency not in exchange_rates or to_currency not in exchange_rates:
        print("Currency not supported.")
        return
    usd_amount = amount / exchange_rates[from_currency]
    result = usd_amount * exchange_rates[to_currency]
    print(f"\n{amount} {from_currency} = {result:.2f} {to_currency}")
print("=== Currency Converter ===")
amount = float(input("Enter amount: "))
from_currency = input("From Currency (USD, INR, EUR, GBP, JPY): ").upper()
to_currency = input("To Currency (USD, INR, EUR, GBP, JPY): ").upper()

currency_converter(amount, from_currency, to_currency)