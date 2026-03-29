from solana.rpc.api import Client
from spl.token._layouts import ACCOUNT_LAYOUT, MINT_LAYOUT
import base64
import struct
# from solana.publickey import PublicKey
from solders.pubkey import Pubkey


def get_pumpswap_pool_prices(
    rpc_url: str,
    token_a_vault: str,
    token_b_vault: str,
    token_a_mint: str,
    token_b_mint: str
) -> tuple[float, float]:
    """
    Get the current price ratio between two tokens in a Solana liquidity pool.

    Args:
        rpc_url: Solana RPC endpoint
        token_a_vault: Public key of Token A vault
        token_b_vault: Public key of Token B vault
        token_a_mint: Public key of Token A mint
        token_b_mint: Public key of Token B mint

    Returns:
        (price_b_in_a, price_a_in_b) tuple
    """
    client = Client(rpc_url)

    def _get_decimals(mint_pubkey: str) -> int:
        mint_pubkey = Pubkey.from_string(mint_pubkey)
        resp = client.get_account_info(mint_pubkey)
        print(resp) # TEMP
        if not resp["result"]["value"]:
            raise ValueError(f"No mint data for {mint_pubkey}")
        data = base64.b64decode(resp["result"]["value"]["data"][0])
        mint_info = MINT_LAYOUT.parse(data)
        return mint_info.decimals

    def _get_balance(account_pubkey: str, decimals: int) -> float:
        account_pubkey = Pubkey.from_string(account_pubkey)
        resp = client.get_account_info(account_pubkey)
        if not resp["result"]["value"]:
            raise ValueError(f"No account data for {account_pubkey}")
        data = base64.b64decode(resp["result"]["value"]["data"][0])
        parsed = ACCOUNT_LAYOUT.parse(data)
        raw_amount = struct.unpack("<Q", parsed.amount)[0]
        return raw_amount / (10 ** decimals)

    dec_a = _get_decimals(token_a_mint)
    dec_b = _get_decimals(token_b_mint)

    amount_a = _get_balance(token_a_vault, dec_a)
    amount_b = _get_balance(token_b_vault, dec_b)

    if amount_a == 0 or amount_b == 0:
        raise ZeroDivisionError("One of the vault balances is zero")

    price_b_in_a = amount_a / amount_b
    price_a_in_b = amount_b / amount_a

    return price_b_in_a, price_a_in_b


# Example usage:
if __name__ == "__main__":
    RPC_URL = "https://api.mainnet-beta.solana.com"
    TOKEN_A_VAULT = "3HWM9hhtJBiFazRU4k6BHaCpX5aJ95EeztETjYB1umat"  # Token A vault pubkey
    TOKEN_B_VAULT = "Ge4v62tkRDVkMpxKGPeUvH2CYDff6sXZaxmFep5sz6ie"  # Token B vault pubkey
    TOKEN_A_MINT  = "B3eYHYLwitHsPd5d5URKUYxwjwsugdmp34EgPEHrpump"  # Token A mint pubkey
    TOKEN_B_MINT  = "So11111111111111111111111111111111111111112"  # Token B mint pubkey

    b_in_a_price, a_in_b_price = get_pool_prices(RPC_URL, TOKEN_A_VAULT, TOKEN_B_VAULT, TOKEN_A_MINT, TOKEN_B_MINT)

    print(f"1 Token B = {b_in_a:.8f} Token A")
    print(f"1 Token A = {a_in_b:.8f} Token B")
