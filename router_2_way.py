def find_arbitrage_routes(data_clean):
    """
    Finds arbitrage routes from a list of pool dicts (data_clean) where each dict has:
      {
         "dex": "orca" or "meteora",
         "token_a_mint": <str>,
         "token_a_price": <float>,
         "token_b_mint": <str>,
         "token_b_price": <float>
      }
      
    The assumption is that each dict represents a pair that involves "sol" and another token.
    The function builds routes that start with "sol", exchange for an intermediate token in one pool,
    and then exchange that token back to "sol" in a pool from a different DEX.
    
    A valid arbitrage route is recorded if the total conversion rate (starting with 1 sol) is > 1.
    The route is recorded as a dict with keys:
      - "buy_dex": DEX used for the first conversion (sol → intermediate)
      - "sell_dex": DEX used for the second conversion (intermediate → sol)
      - "intermediate_token": the token exchanged in between
      - "buy_rate": conversion rate from sol to intermediate token on buy_dex
      - "sell_rate": conversion rate from intermediate token to sol on sell_dex
      - "final_rate": product of rate_buy * rate_sell (profit factor)
    
    Returns a list of route dictionaries.
    """
    ROUTES_LIST = []
    
    # Loop over each pool for the first leg (sol -> token)
    for pool1 in data_clean:
        # Determine if pool1 supports conversion from sol to some intermediate token.
        if pool1["token_a_mint"] == "sol":
            intermediate_token = pool1["token_b_mint"]
            # When sol is token_a, conversion is: sol -> token_b
            rate_buy = pool1["token_b_price"] / pool1["token_a_price"]
        elif pool1["token_b_mint"] == "sol":
            intermediate_token = pool1["token_a_mint"]
            # When sol is token_b, conversion is: sol -> token_a
            rate_buy = pool1["token_a_price"] / pool1["token_b_price"]
        else:
            # Skip pools that do not involve "sol"
            continue

        # For each valid pool1, look for a pool2 (on a different DEX) that supports conversion from intermediate token back to sol.
        for pool2 in data_clean:
            # Ensure we are trading across different DEX
            if pool2["dex"] == pool1["dex"]:
                continue

            # Check if pool2 supports conversion from intermediate_token to sol.
            if pool2["token_a_mint"] == "sol" and pool2["token_b_mint"] == intermediate_token:
                # In pool2, converting token_b (which is the intermediate) into sol (token_a)
                rate_sell = pool2["token_a_price"] / pool2["token_b_price"]
            elif pool2["token_b_mint"] == "sol" and pool2["token_a_mint"] == intermediate_token:
                # In pool2, converting token_a (the intermediate) into sol (token_b)
                rate_sell = pool2["token_b_price"] / pool2["token_a_price"]
            else:
                continue  # Skip if pool2 doesn't match the required pair structure

            # Compute the total conversion factor starting with 1 sol.
            final_rate = rate_buy * rate_sell

            # Record the route if it yields a profit (final_rate > 1)
            if final_rate > 1:
                route = {
                    "buy_dex": pool1["dex"],
                    "sell_dex": pool2["dex"],
                    "intermediate_token": intermediate_token,
                    "buy_rate": rate_buy,
                    "sell_rate": rate_sell,
                    "final_rate": final_rate
                }
                ROUTES_LIST.append(route)
                
    return ROUTES_LIST

# Example usage:
DATA_CLEAN = [
    {"dex": "orca", "token_a_mint": "sol", "token_a_price": 1, "token_b_mint": "usdc", "token_b_price": 160},
    {"dex": "meteora", "token_a_mint": "sol", "token_a_price": 1, "token_b_mint": "usdc", "token_b_price": 155},
    {"dex": "meteora", "token_a_mint": "doge", "token_a_price": 2, "token_b_mint": "usdc", "token_b_price": 255},
    {"dex": "orca", "token_a_mint": "sol", "token_a_price": 1, "token_b_mint": "usdt", "token_b_price": 156},
    # You can add more pool dicts here...
]

routes = find_arbitrage_routes(DATA_CLEAN)
print("Arbitrage routes found:")
for r in routes:
    print(r)
