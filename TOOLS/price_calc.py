from decimal import Decimal, getcontext

getcontext().prec = 80  # high precision for large integers

# Raw values from the pool
swap_quote_in = Decimal("13108820254127133073126235016913080")
swap_base_out = Decimal("182733872934025144571630985144172544")
quote_lot_size = Decimal("500")
base_lot_size = Decimal("1000000")
quote_decimals = 6  # USDC
base_decimals = 9  # SOL

# Convert to token units
quote_amount = swap_quote_in / quote_lot_size / (10 ** quote_decimals)
base_amount = swap_base_out / base_lot_size / (10 ** base_decimals)

# Price of 1 base token in quote token
price = quote_amount / base_amount
print(f"Price: {price:.12f}")
