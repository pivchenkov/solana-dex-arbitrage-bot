from tabulate import tabulate
# from solana.publickey import PublicKey
import base58
from construct import Adapter, Array, Byte
from borsh_construct import CStruct, U8, U16, U64, U128, I32
from decimal import Decimal, getcontext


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
        "dex": "orca",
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
        "token_price":                    token_price
    }

    return item_new


class PublicKeyAdapter(Adapter):
    def _decode(self, obj, context, path):
        return base58.b58encode(bytes(obj)).decode("utf-8")

    def _encode(self, obj, context, path):
        return list(base58.b58decode(obj))


PublicKey = PublicKeyAdapter(Array(32, Byte))
AccountDiscriminator = Array(8, U8)

WhirlpoolRewardInfo = CStruct(
    "mint" / PublicKey,
    "vault" / PublicKey,
    "authority" / PublicKey,
    "emissionsPerSecondX64" / U128,
    "growthGlobalX64" / U128,
)

OrcaPoolLayout = CStruct(
    "account_discriminator"        / AccountDiscriminator,
    "whirlpoolsConfig"             / PublicKey,
    "whirlpoolBump"                / Array(1, U8),
    "tickSpacing"                  / U16,
    "feeTierIndexSeed"             / Array(2, U8),
    "feeRate"                      / U16,
    "protocolFeeRate"              / U16,
    "liquidity"                    / U128,
    "sqrt_price"                   / U128,
    "tickCurrentIndex"             / I32,
    "protocolFeeOwedA"             / U64,
    "protocolFeeOwedB"             / U64,
    "token_a_mint"                 / PublicKey,
    "token_a_vault"                / PublicKey,
    "feeGrowthGlobalA"             / U128,
    "token_b_mint"                 / PublicKey,
    "token_b_vault"                / PublicKey,
    "feeGrowthGlobalB"             / U128,
    "rewardLastUpdatedTimestamp"   / U64,
    "rewardInfos"                  / Array(3, WhirlpoolRewardInfo),
)


async def extract_data_orca(data_decoded, pool):
    try:
        parsed_data = OrcaPoolLayout.parse(data_decoded)
        token_price = _calculate_token_price(parsed_data["sqrt_price"])
        result = _prepare_result_item(parsed_data, token_price)
    except:
        return False
    else:
        return result



def main():
    pass


if __name__ == "__main__":
    main()