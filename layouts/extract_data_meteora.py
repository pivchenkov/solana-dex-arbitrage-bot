import base58
from construct import Bytes, Array, Adapter, Byte
from borsh_construct import CStruct, U8, U16, U32, U64, U128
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


AccountDiscriminator = Array(4, U8)

BaseFeeStruct = CStruct(
    "cliff_fee_numerator"   / U64,
    "fee_scheduler_mode"    / U32,
    "padding0_u8"           / Array(5, U8),
    "number_of_period"      / U32,
    "period_frequency"      / U64,
    "reduction_factor"      / U64,
    "padding1_u8"           / U8,
)

DynamicFeeStruct = CStruct(
    "initialized"                / U8,
    "padding_u8"                 / Array(7, U8),
    "max_volatility_accumulator" / U64,
    "variable_fee_control"       / U8,
    "bin_step"                   / U8,
    "filter_period"              / U32,
    "decay_period"               / U32,
    "reduction_factor"           / U32,
    "last_update_timestamp"      / U64,
    "bin_step_u128"              / U128,
    "sqrt_price_reference"       / U128,
    "volatility_accumulator"     / U128,
    "volatility_reference"       / U128,
)

PoolFeesStruct = CStruct(
    "base_fee"               / BaseFeeStruct,
    "protocol_fee_percent"   / U8,
    "partner_fee_percent"    / U8,
    "referral_fee_percent"   / U8,
    "padding2_u8"            / Array(5, U8),
    "dynamic_fee"            / DynamicFeeStruct,
    "padding2_u64"           / Array(2, U64),
)

PoolMetrics = CStruct(
    "total_lp_a_fee"        / U128,
    "total_lp_b_fee"        / U128,
    "total_protocol_a_fee"  / U64,
    "total_protocol_b_fee"  / U64,
    "total_partner_a_fee"   / U64,
    "total_partner_b_fee"   / U64,
    "total_position"        / U64,
    "metrics_padding_u64"   / U64,
)

# ─── reward‐info stub (fill in your real fields) ────────────────────────────────

RewardInfoStruct = CStruct(
    # e.g.
    # "reward_vault"          / Bytes(32),
    # "reward_rate_per_second"/ U128,
    # "last_update_timestamp" / U64,
)

# ─── top‐level pool layout ─────────────────────────────────────────────────────

MeteoraPoolLayout = CStruct(
    "account_discriminator"   / AccountDiscriminator,
    "pool_fees"               / PoolFeesStruct,
    "token_a_mint"            / PublicKey58,
    "token_b_mint"            / PublicKey58,
    # "token_a_vault"           / Bytes(32),
    # "token_b_vault"           / Bytes(32),
    "token_a_vault"           / PublicKey58,
    "token_b_vault"           / PublicKey58,
    "whitelisted_vault"       / Bytes(32),
    "partner"                 / Bytes(32),

    # core state
    "liquidity"               / U128,
    "padding_liquidity_u128"  / U128,
    "protocol_a_fee"          / U64,
    "protocol_b_fee"          / U64,
    "partner_a_fee"           / U64,
    "partner_b_fee"           / U64,
    "sqrt_min_price"          / U128,
    "sqrt_max_price"          / U128,
    "sqrt_price"              / U128,
    "activation_point"        / U64,
    "activation_type"         / U8,
    "pool_status"             / U8,
    "token_a_flag"            / U8,
    "token_b_flag"            / U8,
    "collect_fee_mode"        / U8,
    "pool_type"               / U8,
    "padding0_u8"             / Array(5, U8),


    # THE NEXT PART STILL DOESN'T WORK
    # fees-per-liquidity
    # "fee_a_per_liquidity"     / Array(32, U128),
    # "fee_b_per_liquidity"     / Array(32, U128),
    # "permanent_lock_liquidity"/ U128,

    # # metrics
    # "metrics"                 / PoolMetrics,

    # # explicit 2×U64 pad
    # "padding1_u64"            / Array(2, U64),

    # # reward infos
    # "reward_infos"            / Array(2, RewardInfoStruct),
)


async def extract_data_meteora(data_decoded):
    info = "OK"
    try:
        parsed_data = MeteoraPoolLayout.parse(data_decoded)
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