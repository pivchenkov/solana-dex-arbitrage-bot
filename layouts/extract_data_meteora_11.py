import base58
from construct import Bytes, Array, Adapter, Byte
from borsh_construct import CStruct, U8, U16, U32, U64, U128, Bool
from tabulate import tabulate
from decimal import Decimal, getcontext


def _validate_data(data):
    sol_mint = "So11111111111111111111111111111111111111112"
    if data == False:
        return False
    else:
        if data["token_a_mint"] == sol_mint or data["token_b_mint"] == sol_mint:
            return True
        else:
            return False


def _calculate_token_price(sqrt_price_q64_64: int) -> Decimal:
    getcontext().prec = 40
    """
    Given sqrt_price (Q64.64 int) for √(USDC/SOL):
    Returns how many SOL you get for 1 USDC, factoring in
    SOL decimals = 9, USDC decimals = 6.
    """
    # 1) Convert Q64.64 → Decimal
    sp = Decimal(sqrt_price_q64_64)
    scale = Decimal(2) ** 64

    # 2) q = √(USDC/SOL) in human units
    q = sp / scale

    # 3) raw_ratio = USDC per SOL = q^2
    raw_tokena_per_tokenb = q * q

    # 4) adjust for token decimals (SOL=9, USDC=6)
    tokena_per_tokenb = raw_tokena_per_tokenb * Decimal(10 ** (9 - 6))

    # 5) invert to get SOL per USDC
    try:
        inverted = Decimal(1) / tokena_per_tokenb
    except:
        return False
    else:
        return inverted


def _prepare_result_item(parsed_data: dict, token_price) -> dict:
    item_new = {
        "dex":                            "meteora",
        # "whirlpoolsConfig":             result["whirlpoolsConfig"],
        # "whirlpoolBump":                result["whirlpoolBump"],
        # "tickSpacing":                  result["tickSpacing"],
        # "feeTierIndexSeed":             result["feeTierIndexSeed"],
        # "feeRate":                      result["feeRate"],
        # "protocolFeeRate":              result["protocolFeeRate"],
        # "liquidity":                    result["liquidity"],
        "sqrt_price":                     parsed_data["sqrt_price"],
        # "tickCurrentIndex":             result["tickCurrentIndex"],
        # "protocolFeeOwedA":             result["protocolFeeOwedA"],
        # "protocolFeeOwedB":             result["protocolFeeOwedB"],
        "token_a_mint":                   parsed_data["token_a_mint"],
        "token_a_vault":                  parsed_data["token_a_vault"],
        # "feeGrowthGlobalA":             result["feeGrowthGlobalA"],
        "token_b_mint":                   parsed_data["token_b_mint"],
        "token_b_vault":                  parsed_data["token_b_vault"],
        # "feeGrowthGlobalB":             result["feeGrowthGlobalB"],
        # "rewardLastUpdatedTimestamp":   result["rewardLastUpdatedTimestamp"],
        # "rewardInfos":                  result["rewardInfos"],
        "token_price":                    token_price,
        "pool":                           parsed_data["pool"]
    }

    return item_new


class PublicKeyAdapter58(Adapter):
    def _decode(self, obj, context, path):
        return base58.b58encode(bytes(obj)).decode("utf-8")

    def _encode(self, obj, context, path):
        return list(base58.b58decode(obj))


PublicKey58 = PublicKeyAdapter58(Array(32, Byte))

AccountDiscriminator = Array(8, U8)



MeteoraPoolLayout = CStruct(
    "account_discriminator"   / AccountDiscriminator,
    "lp_mint"                 / PublicKey58,
    "token_a_mint"            / PublicKey58,
    "token_b_mint"            / PublicKey58,
    "token_a_vault"           / PublicKey58,
    "token_b_vault"           / PublicKey58,
    "lp_a_vault"              / PublicKey58,
    "lp_b_vault"              / PublicKey58,
    "lp_a_vault_bump"         / PublicKey58,
    "enabled"                 / Bool,
    "token_a_protocol_fee"    / PublicKey58,
    "token_b_protocol_fee"    / PublicKey58,
    "fee_last_updated_at"     / U64,



)






async def extract_data_meteora(data_decoded):
    info = "OK"
    try:
        parsed_data = MeteoraPoolLayout.parse(data_decoded)
        # print(parsed_data)  # TEMP
        try:
            item_new_validate_status = _validate_data(parsed_data)
        except Exception as exc:
            info = "Error validating data: " + str(exc)
            return False, info
        else:
            if item_new_validate_status == False:
                info = "Error validating data"
                return False, info
        try:
            token_price = _calculate_token_price(parsed_data["sqrt_price"])
        except Exception as exc:
            info = "Error calculating price: " + str(exc)
            return False, info
        try:
            result = _prepare_result_item(parsed_data, token_price)
        except Exception as exc:
            info = "Error preparing result item: " + str(exc)
            return False, info
    except Exception as exc:
        info = "Error parsing data: " + str(exc)
        return False, info
    else:
        return result, info


def main():
    pass


if __name__ == "__main__":
    main()