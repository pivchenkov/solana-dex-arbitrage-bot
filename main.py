from time import sleep
from time import time as now
import asyncio
import websockets
import requests
import json
import yaml
import base64
import base58
import aiofiles
from tabulate import tabulate
from time import time
from time import strftime
from decimal import Decimal, getcontext
from layouts.extract_data_orca import extract_data_orca
from layouts.extract_data_meteora_dlmm import extract_data_meteora
# from layouts.extract_data_meteora import extract_data_meteora
from layouts.extract_data_raydium_clmm import extract_data_raydium_clmm as extract_data_raydium
from layouts.extract_data_pumpswap import extract_data_pumpswap
from get_pumpswap_pool_prices import get_pumpswap_pool_prices
import os
import certifi

os.environ['SSL_CERT_FILE'] = certifi.where()




SOLANA_WS_API_URL        = "wss://api.mainnet-beta.solana.com"
GECKOTERMINAL_API_URL = "https://api.geckoterminal.com/api/v2/networks/solana/trending_pools?include=sol"
POOLS_DATA_FILE       = "./pools/trending_pools_all_pages.yaml"
POOLS_PAGES_TO_FETCH  = 3
SOL_MINT              = "So11111111111111111111111111111111111111112"
DATA_RECEIVED = []
DATA_CLEAN    = []
ROUTES_LIST = []
SYSTEM_LOG    = []
ERROR_LOG     = []
ORDERS_LOG    = []
IGNORED_POOLS = []
MAIN_DELAY                = 0.01
LOGGING_DELAY             = 20
SUBSCRIPTION_DELAY       = 0.75
PRINT_STATISTICS_DELAY   = 5
DUMP_RAW_DATA_DELAY      = 5
WS_ERROR_RECONNECT_DELAY = 5
# DEX_IN_USE = set(["meteora","meteora-damm-v2","raydium", "raydium-clmm","orca","pumpswap"])
DEX_IN_USE = set(["meteora"])
# DEX_IN_USE = set(["orca"])
# DEX_IN_USE = set(["raydium-clmm"])
# DEX_IN_USE = set(["raydium"])
# DEX_IN_USE = set(["pumpswap"])


def find_arbitrage_routes():
    """
    Finds arbitrage routes from a list of pool dicts (DATA_CLEAN) where each dict has:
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

    
    # Loop over each pool for the first leg (sol -> token)
    for first_pool in DATA_CLEAN:
        # Determine if pool1 supports conversion from sol to some intermediate token.
        if first_pool["token_a_mint"] == SOL_MINT:
            intermediate_token = first_pool["token_b_mint"]
            for final_pool in DATA_CLEAN:
                if final_pool["token_a_mint"] == intermediate_token:
                    route = {
                    "buy_pool": first_pool["creator"],
                    "sell_pool": final_pool["creator"],
                    "intermediate_token": intermediate_token,
                    "buy_rate": rate_buy,
                    "sell_rate": rate_sell,
                    "final_rate": final_rate
                    }








            # When sol is token_a, conversion is: sol -> token_b
            rate_buy = pool["token_b_price"] / pool["token_a_price"]
        elif pool["token_b_mint"] == SOL_MINT:
            intermediate_token = pool["token_a_mint"]
            # When sol is token_b, conversion is: sol -> token_a
            rate_buy = pool["token_a_price"] / pool["token_b_price"]
        else:
            # Skip pools that do not involve "sol"
            continue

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
                
    return True


def load_pools_data():
    # with open("./pools/raydium_clmm.yaml", "r") as file:
    #     RAYDIUM_POOLS = yaml.safe_load(file)

    # with open("./pools/meteora_dlmm.yaml", "r") as file:
    #     METEORA_POOLS = yaml.safe_load(file)

    # with open("./pools/orca_whirlpools.yaml", "r") as file:
    #     ORCA_POOLS = yaml.safe_load(file)

    print("Reading pools data...")
    try:
        with open(POOLS_DATA_FILE, "r") as file:
            all_pools = yaml.safe_load(file)
    except:
        print("Error reading pools data")
        return False
    else:
        print("Pools read: ", len(all_pools))
        return all_pools


def download_pools_data():
    # # Fetch JSON
    # resp = requests.get(GECKOTERMINAL_API_URL, headers={"accept": "application/json"})
    # resp.raise_for_status()
    # data = resp.json()

    # # Convert to YAML (safe dump) and write to file
    # with open("./trending_pools.yaml", "w", encoding="utf-8") as f:
    #     yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)


    headers = {"accept": "application/json"}
    all_data = []

    for page in range(1, POOLS_PAGES_TO_FETCH + 1):  # pages 1 through 10
        params = {"page": page}
        resp = requests.get(GECKOTERMINAL_API_URL, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        json_data = resp.json()
        # Store just the "data" array — or keep full json_data if you want metadata too
        all_data.extend(json_data.get("data", []))
        print(f"Fetched page {page} with {len(json_data.get('data', []))} pools")
        sleep(0.75)  # polite delay


    # Write combined results to YAML
    with open(POOLS_DATA_FILE, "w", encoding="utf-8") as f:
        yaml.safe_dump(all_data, f, sort_keys=False, allow_unicode=True)


async def logging_to_file():
    
    while True:
        if len(SYSTEM_LOG) > 0:
            text = ""
            while SYSTEM_LOG:
                item = SYSTEM_LOG.pop()
                text = text + item + "\n"
            await write_to_file("system.log", text, "a")
        if len(ERROR_LOG) > 0:
            text = ""
            while ERROR_LOG:
                item = ERROR_LOG.pop()
                text = text + item + "\n"
            await write_to_file("error.log", text, "a")
        if len(ORDERS_LOG) > 0:
            text = ""
            while ORDERS_LOG:
                item = ORDERS_LOG.pop()
                text = text + item + "\n"
            await write_to_file("orders.log", text, "a")

        await asyncio.sleep(LOGGING_DELAY)


async def validate_data(data):
    if data == False:
        return False
    else:
        if data["token_a_mint"] == SOL_MINT or data["token_b_mint"] == SOL_MINT:
            return True
        else:
            return False


async def write_to_file(filename, data, mode):
    async with aiofiles.open(filename, mode) as file:
        # await file.write(json.dumps(data, indent=4))
        await file.write(str(data))


async def print_dict_as_table(data: dict):
    try:
        """Prints a dictionary as a formatted table using tabulate."""
        table_data = [(key, value) for key, value in data.items()]
        print(tabulate(table_data, headers=["Key", "Value"], tablefmt="grid"))
    except:
        print("Table printing error")



### !!!!!!!   THE DEX TEST SORTING IS HAPPENING HERE
async def dump_raw_data(dex_to_dump):
    while True:
        await asyncio.sleep(DUMP_RAW_DATA_DELAY)
        # print(f"DATA_RECEIVED length: {len(DATA_RECEIVED)}")
        for item in DATA_RECEIVED:
            # print("DEX: ", item["dex"], "\n")
            if item["dex"] == dex_to_dump:
                to_write = (
                    "DEX: "
                    + str(item["dex"])
                    + "\ndata_raw: "
                    + str(item["data_raw"])
                    + "\ndata_decoded_base58: "
                    + str(item["data_decoded_base58"])
                    + "\ndata_decoded_base64: "
                    + str(item["data_decoded_base64"])
                )
                await write_to_file("data.txt", to_write, "w")


async def print_statistics():
    while True:
        await asyncio.sleep(PRINT_STATISTICS_DELAY)

        # if len(DATA_CLEAN) > 0:
        print("\033c", end="")

        data_clean_length = len(DATA_CLEAN)
        data_received_length = len(DATA_RECEIVED)
        ignored_pools_length = len(IGNORED_POOLS)
        print(
            "\n\n",
            "CURRENT TIME: ",
            strftime("%H:%M:%S"),
            "\n",
            "DATA RECEIVED: ",
            data_received_length,
            "\n",
            "IGNORED POOLS: ",
            ignored_pools_length,
            "\n",
            "DATA CLEAN: ",
            data_clean_length,
            "\n\n",
        )

        # print(IGNORED_POOLS)

        for item_number in range(data_clean_length):
            await print_dict_as_table(DATA_CLEAN[item_number])


async def resolve_data():
    while True:
        if len(DATA_RECEIVED) > 0:
            item = DATA_RECEIVED.pop(0)
    ###############################################################################################
    ####################################### ORCA ##################################################
    ###############################################################################################
            if (item["dex"] == "orca") and (item["pool"] not in IGNORED_POOLS):
                item_new = await extract_data_orca(item["data_decoded_base64"])
                item_new_validate_status = await validate_data(item_new)
                if item_new == False or item_new_validate_status == False:
                    ERROR_LOG.append("Error decoding Orca pool " + item["pool"] + " data")
                    IGNORED_POOLS.append(item["pool"])
                    continue
                else:
                    if len(DATA_CLEAN) > 0:
                        for item_old in DATA_CLEAN:
                            if (
                                item_old["dex"] == item_new["dex"]
                                and item_old["token_a_vault"] == item_new["token_a_vault"]
                                and item_old["token_b_vault"] == item_new["token_b_vault"]
                            ):
                                DATA_CLEAN.remove(item_old)
                    DATA_CLEAN.append(item_new)
    ###############################################################################################
    ##################################### METEORA #################################################
    ###############################################################################################
            if (item["dex"] == "meteora") and (item["pool"] not in IGNORED_POOLS):
                item_new, info  = await extract_data_meteora(item["data_decoded_base64"])
                if item_new == False or item_new_validate_status == False:
                    ERROR_LOG.append("Error decoding Meteora pool " + item["pool"] + " data: " + str(info))
                    IGNORED_POOLS.append(item["pool"])
                    continue
                else:
                    if len(DATA_CLEAN) > 0:
                        for item_old in DATA_CLEAN:
                            if (
                                item_old["dex"] == item_new["dex"]
                                and item_old["token_a_vault"] == item_new["token_a_vault"]
                                and item_old["token_b_vault"] == item_new["token_b_vault"]
                            ):
                                DATA_CLEAN.remove(item_old)
                    DATA_CLEAN.append(item_new)
    ###############################################################################################
    ##################################### RAYDIUM #################################################
    ###############################################################################################
            if item["dex"] == "raydium-clmm":
                result = await extract_data_raydium(item["data_decoded_base64"])
                result_validate_status = await validate_data(result)
                if result == False or result_validate_status == False:
                    ERROR_LOG.append("Error decoding Raydium-CLMM pool " + item["pool"] + " data")
                    IGNORED_POOLS.append(item["pool"])
                else:
                    # token_price = await calculate_token_price(result["sqrt_price"])
                    item_new = {
                        "dex":                            "raydium-clmm",
                        # "whirlpoolsConfig":             result["whirlpoolsConfig"],
                        # "whirlpoolBump":                result["whirlpoolBump"],
                        # "tickSpacing":                  result["tickSpacing"],
                        # "feeTierIndexSeed":             result["feeTierIndexSeed"],
                        # "feeRate":                      result["feeRate"],
                        # "protocolFeeRate":              result["protocolFeeRate"],
                        # "liquidity":                    result["liquidity"],
                        # "sqrt_price":                    result["sqrt_price"],    # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                        # "tickCurrentIndex":             result["tickCurrentIndex"],
                        # "protocolFeeOwedA":             result["protocolFeeOwedA"],
                        # "protocolFeeOwedB":             result["protocolFeeOwedB"],
                        "token_a_mint":                   result["token_a_mint"],
                        "token_a_vault":                  result["token_a_vault"],
                        # "feeGrowthGlobalA":             result["feeGrowthGlobalA"],
                        "token_b_mint":                   result["token_b_mint"],
                        "token_b_vault":                  result["token_b_vault"],
                        # "feeGrowthGlobalB":             result["feeGrowthGlobalB"],
                        # "rewardLastUpdatedTimestamp":   result["rewardLastUpdatedTimestamp"],
                        # "rewardInfos":                  result["rewardInfos"],
                        # "tokenPrice":                   token_price               # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                    }
                    if len(DATA_CLEAN) > 0:
                        for item_old in DATA_CLEAN:
                            if (
                                item_old["dex"] == item_new["dex"]
                                and item_old["token_a_vault"] == item_new["token_a_vault"]
                                and item_old["token_b_vault"] == item_new["token_b_vault"]
                            ):
                                DATA_CLEAN.remove(item_old)
                    DATA_CLEAN.append(item_new)
    ###############################################################################################
    ##################################### PUMPSWAP #################################################
    ###############################################################################################
            if item["dex"] == "pumpswap":
                result = await extract_data_pumpswap(item["data_decoded_base64"])
                result_validate_status = await validate_data(result)
                if result == False or result_validate_status == False:
                    ERROR_LOG.append("Error decoding Pumpswap pool " + item["pool"] + " data")
                    IGNORED_POOLS.append(item["pool"])
                else:
                    # token_price = await calculate_token_price(result["sqrt_price"])
                    b_in_a_price, a_in_b_price = get_pool_prices(SOLANA_WS_API_URL, result["token_a_vault"], result["token_b_vault"], result["token_a_mint"], result["token_b_mint"])
                    item_new = {
                        "dex":                            "pumpswap",
                        # "whirlpoolsConfig":             result["whirlpoolsConfig"],
                        # "whirlpoolBump":                result["whirlpoolBump"],
                        # "tickSpacing":                  result["tickSpacing"],
                        # "feeTierIndexSeed":             result["feeTierIndexSeed"],
                        # "feeRate":                      result["feeRate"],
                        # "protocolFeeRate":              result["protocolFeeRate"],
                        # "liquidity":                    result["liquidity"],
                        # "sqrt_price":                    result["sqrt_price"],    # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                        # "tickCurrentIndex":             result["tickCurrentIndex"],
                        # "protocolFeeOwedA":             result["protocolFeeOwedA"],
                        # "protocolFeeOwedB":             result["protocolFeeOwedB"],
                        "token_a_mint":                   result["token_a_mint"],
                        "token_a_vault":                  result["token_a_vault"],
                        # "feeGrowthGlobalA":             result["feeGrowthGlobalA"],
                        "token_b_mint":                   result["token_b_mint"],
                        "token_b_vault":                  result["token_b_vault"],
                        # "feeGrowthGlobalB":             result["feeGrowthGlobalB"],
                        # "rewardLastUpdatedTimestamp":   result["rewardLastUpdatedTimestamp"],
                        # "rewardInfos":                  result["rewardInfos"],
                        # "tokenPrice":                   token_price               # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                        "b_in_a_price":                   b_in_a_price,
                        "a_in_b_price":                   a_in_b_price,
                    }
                    if len(DATA_CLEAN) > 0:
                        for item_old in DATA_CLEAN:
                            if (
                                item_old["dex"] == item_new["dex"]
                                and item_old["token_a_vault"] == item_new["token_a_vault"]
                                and item_old["token_b_vault"] == item_new["token_b_vault"]
                            ):
                                DATA_CLEAN.remove(item_old)
                    DATA_CLEAN.append(item_new)

        # Yield control to the event loop
        await asyncio.sleep(MAIN_DELAY)


async def subscribe_accounts(dex_name_list, all_pools):
    async def connect_and_subscribe():
        while True:
            try:
                async with websockets.connect(SOLANA_WS_API_URL) as ws:
                    print("Connected to WebSocket.")

                    # sub_id -> {'dex': str, 'address': str}
                    subscriptions = {}

                    # 1) Send subscriptions and capture sub_ids
                    for pool in all_pools:
                        dex = pool["relationships"]["dex"]["data"]["id"]
                        if dex not in dex_name_list:
                            continue
                        await asyncio.sleep(SUBSCRIPTION_DELAY)
                        addr = pool["attributes"]["address"]

                        req = {
                            "jsonrpc": "2.0",
                            "id": addr,  # allowed to be a string; used to match the SUBSCRIBE RESPONSE only
                            "method": "accountSubscribe",
                            "params": [addr, {"encoding": "base64"}],  # add "commitment" if desired
                        }
                        print(f"Subscribing to {dex} DEX pool {addr}")
                        await ws.send(json.dumps(req))

                        # Wait until we get the subscribe response with matching id
                        while True:
                            raw = await ws.recv()
                            msg = json.loads(raw)

                            # Subscription response (has "id" == addr)
                            if msg.get("id") == addr:
                                if "error" in msg:
                                    print(f"Subscribe failed for {addr}: {msg['error']}")
                                else:
                                    sub_id = msg["result"]
                                    subscriptions[sub_id] = {"dex": dex, "address": addr}
                                    print(f"Subscribed to {addr} (dex={dex}) with sub_id={sub_id}")
                                break

                            # Interleaved notification – handle it immediately
                            if msg.get("method") == "accountNotification":
                                handle_account_notification(msg, subscriptions)

                    # 2) Main receive loop
                    while True:
                        raw = await ws.recv()
                        msg = json.loads(raw)

                        if msg.get("method") == "accountNotification":
                            handle_account_notification(msg, subscriptions)

                        # You might also want to handle pings, slot updates, etc.

            except (websockets.ConnectionClosedError,
                    websockets.ConnectionClosedOK,
                    websockets.InvalidState) as e:
                print(f"WebSocket error: {e}. Reconnecting in 5 seconds...")
                await asyncio.sleep(WS_ERROR_RECONNECT_DELAY)

    def handle_account_notification(msg, subscriptions):
        try:
            sub_id = msg["params"]["subscription"]
            meta = subscriptions.get(sub_id)
            if not meta:
                # Notification for an unknown sub_id (e.g., after reconnect before resubscribe)
                return

            value = msg["params"]["result"]["value"]
            # value can be None if the account doesn't exist; guard carefully
            if not value or "data" not in value or not value["data"]:
                data_raw = ""
            else:
                # For encoding="base64", data is ["<base64>", "base64"]
                data_raw = value["data"][0] if isinstance(value["data"], list) else ""

            try:
                decoded_base64 = base64.b64decode(data_raw) if data_raw else b""
            except Exception:
                decoded_base64 = b""

            try:
                decoded_base58 = base58.b58decode(data_raw) if data_raw else b""
            except Exception:
                decoded_base58 = b""

            result = {
                "dex":                 meta["dex"],
                "pool":                meta["address"],
                "data_raw":            data_raw,
                "data_decoded_base58": decoded_base58,
                "data_decoded_base64": decoded_base64,
                "timestamp":           int(now()),
            }

            # print(f"Data item from {meta['dex']} DEX {meta['address']} FOUND")
            if result["dex"] in DEX_IN_USE:
                # print(f"Data item from {meta['dex']} DEX {meta['address']} pool is added to DATA_RECEIVED")
                DATA_RECEIVED.append(result)

        except KeyError as ke:
            print(f"Malformed accountNotification: missing {ke}")
        except Exception as ex:
            print(f"Error handling notification: {ex}")

    await connect_and_subscribe()


async def background_tasks(dex_in_use, all_pools):

    tasks = [
        # asyncio.create_task(subscribe_accounts("raydium", RAYDIUM_POOLS)),
        # asyncio.create_task(subscribe_accounts("meteora", METEORA_POOLS)),
        # asyncio.create_task(subscribe_accounts("orca", ORCA_POOLS)),
        asyncio.create_task(subscribe_accounts(dex_in_use, all_pools)),
        # asyncio.create_task(dump_raw_data("meteora")),
        asyncio.create_task(resolve_data()),
        asyncio.create_task(print_statistics()),
        asyncio.create_task(logging_to_file()),
    ]

    await asyncio.gather(*tasks)  # Run coroutines concurrently


def main():
    # download_pools_data()
    all_pools = load_pools_data()
    asyncio.run(background_tasks(DEX_IN_USE, all_pools))


if __name__ == "__main__":
    main()
