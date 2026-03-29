from base58 import b58encode, b58decode
from base64 import b64encode, b64decode
from construct import Bytes, Array, Adapter, Byte
from borsh_construct import CStruct, U8, U16, U32, U64, U128, I8, I32, I64, I128
from tabulate import tabulate
from decimal import Decimal, getcontext


def validate_data(data):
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
        # Convert list of 32 ints to bytes and then to Base58 string.
        return b58encode(bytes(obj)).decode("utf-8")

    def _encode(self, obj, context, path):
        # Convert Base58 string into a list of 32 ints.
        return list(b58decode(obj))


PublicKey58 = PublicKeyAdapter58(Array(32, Byte))
AccountDiscriminator = Array(8, U8)

Parameters = CStruct(
    "base_factor"                  / U16,
    "filter_period"                / U16,
    "decay_period"                 / U16,
    "reduction_factor"             / U16,
    "variable_fee_control"         / U32,
    "max_volatility_accumulator"   / U32,
    "min_bin_id"                   / I32,
    "max_bin_id"                   / I32,
    "protocol_share"               / U16,
    "base_fee_power_factor"        / U8,
    "padding"                      / Array(5, U8),
)

Vparameters = CStruct(
    "volatility_accumulator"       / U32,
    "volatility_reference"         / U32,
    "index_reference"              / I32,
    "padding"                      / Array(4, U8),
    "last_update_timestamp"        / I64,
    "padding_1"                    / Array(8, U8),
)

ProtocolFee = CStruct(
    "amount_a"                     / U64,
    "amount_b"                     / U64,
)

reward_info_bytes = 64 # DOESN'T WORK. NEEDS AN EXACT SIZE
RewardInfo = CStruct(
    "mint"                                           / PublicKey58,
    "vault"                                          / PublicKey58,
    "funder"                                         / PublicKey58,
    "reward_duration"                                / Bytes(reward_info_bytes), # Needs decoding before use: decoded = base64.b64decode(parsed.base64_data)
    "reward_duration_end"                            / Bytes(reward_info_bytes), # Needs decoding before use: decoded = base64.b64decode(parsed.base64_data)
    "reward_rate"                                    / Bytes(reward_info_bytes), # Needs decoding before use: decoded = base64.b64decode(parsed.base64_data)
    "last_update_time"                               / Bytes(reward_info_bytes), # Needs decoding before use: decoded = base64.b64decode(parsed.base64_data)
    "cumulative_seconds_with_empty_liquidity_reward" / Bytes(reward_info_bytes), # Needs decoding before use: decoded = base64.b64decode(parsed.base64_data)
)


MeteoraPoolLayoutDLMM = CStruct(
"account_discriminator"           / AccountDiscriminator,
"parameters"                      / Parameters,
"v_parameters"                    / Vparameters,
"bump_seed"                       / Array(1, U8),
"bin_step_seed"                   / Array(2, U8),
"pair_type"                       / U8,
"active_id"                       / I32,
"bin_step"                        / U16,
"status"                          / U8,
"require_base_factor_seed"        / U8,
"base_factor_seed"                / Array(2, U8),
"activation_type"                 / U8,
"creator_pool_on_off_control"     / U8,
"token_a_mint"                    / PublicKey58,
"token_b_mint"                    / PublicKey58,
"token_a_vault"                   / PublicKey58,
"token_b_vault"                   / PublicKey58,
"protocol_fee"                    / ProtocolFee,
"padding_1"                       / Array(32, U8),


# THE CODE BELOW DOESN'T WORK
# "reward_infos"                    / Array(2, RewardInfo),  # DOESN'T WORK.
# "oracle"                          / PublicKey58,
)





async def extract_data_meteora(data_decoded):
    info = "OK"
    try:
        parsed_data = MeteoraPoolLayoutDLMM.parse(data_decoded)
        try:
            item_new_validate_status = validate_data(parsed_data)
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

