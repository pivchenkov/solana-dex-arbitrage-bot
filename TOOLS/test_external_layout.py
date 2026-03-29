from layouts.extract_data_meteora_11 import extract_data_meteora
import asyncio
import base64
import json
import time
from typing import Dict, Optional, Union
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from tabulate import tabulate


POOL_MAP = {
    1: "HQtEXUxNh3Hb3BgQpqW4XCq3fcHr5JYiGABu61Fg82No",
}



def print_dict_as_table(data: dict):
    """Prints a dictionary as a formatted table using tabulate."""
    table_data = [(key, value) for key, value in data.items()]
    print(tabulate(table_data, headers=["Key", "Value"], tablefmt="grid"))


class PoolLookupError(Exception):
    """Raised when a pool number cannot be resolved to an account address."""

class SolanaRPCError(Exception):
    """Raised for errors returned by the Solana JSON-RPC or transport layer."""







def fetch_solana_pool_data(
    pool: Union[int, str],
    *,
    rpc_url: str = "https://api.mainnet-beta.solana.com",
    pool_map: Optional[Dict[int, str]] = None,
    commitment: str = "finalized",
    timeout: float = 10.0,
    retry: int = 1,
    retry_backoff_sec: float = 0.5,
) -> bytes:
    """
    Fetch a Solana account's data for a given pool and return it as base64-decoded bytes.

    Parameters:
        pool: Either an integer "pool number" (resolved via pool_map) or a base58 account address (str).
        rpc_url: Solana JSON-RPC endpoint.
        pool_map: Mapping from pool numbers (int) to account addresses (str). Required if 'pool' is int.
        commitment: One of "processed", "confirmed", or "finalized".
        timeout: HTTP timeout in seconds for the RPC call.
        retry: Number of retry attempts on transient transport errors.
        retry_backoff_sec: Backoff between retries.

    Returns:
        bytes: The raw account data after base64 decoding.

    Raises:
        PoolLookupError: If 'pool' is an int and no address is found in pool_map.
        ValueError: If the account exists but has no data or unexpected encoding shape.
        SolanaRPCError: For RPC or HTTP transport errors.
    """
    # Resolve the account address
    if isinstance(pool, int):
        if not pool_map or pool not in pool_map:
            raise PoolLookupError(f"No address found for pool number {pool}. Provide a pool_map with this key.")
        pubkey = pool_map[pool]
    elif isinstance(pool, str):
        pubkey = pool.strip()
    else:
        raise TypeError("pool must be an int (pool number) or str (base58 account address).")

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getAccountInfo",
        "params": [pubkey, {"encoding": "base64", "commitment": commitment}],
    }
    data_bytes = json.dumps(payload).encode("utf-8")

    last_err = None
    for attempt in range(retry + 1):
        try:
            req = Request(
                rpc_url,
                data=data_bytes,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(req, timeout=timeout) as resp:
                body = resp.read()
            resp_json = json.loads(body)

            if "error" in resp_json:
                err = resp_json["error"]
                raise SolanaRPCError(f"RPC error {err.get('code')}: {err.get('message')}")

            result = resp_json.get("result", {})
            value = result.get("value")
            if value is None:
                raise ValueError(f"Account not found or unavailable: {pubkey}")

            raw_data = value.get("data")
            # Expected shape: ["<base64_string>", "base64"]
            if isinstance(raw_data, list) and len(raw_data) >= 1 and isinstance(raw_data[0], str):
                b64_str = raw_data[0]
                try:
                    return base64.b64decode(b64_str)
                except Exception as e:
                    raise ValueError(f"Failed to base64-decode account data for {pubkey}: {e}") from e

            # Some nodes may return an object shape in future; handle defensively
            if isinstance(raw_data, dict) and "data" in raw_data:
                inner = raw_data["data"]
                if isinstance(inner, list) and inner and isinstance(inner[0], str):
                    try:
                        return base64.b64decode(inner[0])
                    except Exception as e:
                        raise ValueError(f"Failed to base64-decode account data for {pubkey}: {e}") from e

            raise ValueError(f"Unexpected account data format for {pubkey}: {type(raw_data).__name__}")

        except (HTTPError, URLError) as e:
            last_err = e
            if attempt < retry:
                time.sleep(retry_backoff_sec * (2 ** attempt))
                continue
            raise SolanaRPCError(f"Transport error contacting {rpc_url}: {e}") from e
        except json.JSONDecodeError as e:
            raise SolanaRPCError(f"Malformed JSON-RPC response from {rpc_url}: {e}") from e

    # Should not reach here due to raises in loop
    if last_err:
        raise SolanaRPCError(f"Failed after retries: {last_err}")
    raise SolanaRPCError("Unknown error fetching account data.")







# Define your mapping from pool number to account address


decoded = fetch_solana_pool_data(1, pool_map=POOL_MAP)
print("\n\nData length: " + str(len(decoded)) + "\n\n", "Data decoded: " + str(decoded[:32]) + "\n\n", "Data decoded full: " + str(decoded) + "\n\n")










async def main():
    item_new, info  = await extract_data_meteora(decoded)
    print("item_new: ", item_new)
    print("info: ", info)


if __name__ == "__main__":
    asyncio.run(main())