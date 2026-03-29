from base58 import b58encode, b58decode
from base64 import b64encode, b64decode
from construct import Bytes, Array, Adapter, Byte
from borsh_construct import CStruct, U8, U16, U32, U64, U128, I8, I32, I64, I128
from tabulate import tabulate


DATA_DECODED_BASE64 = b'\xf1\x9am\x04\x11\xb1m\xbcw\xcb\x1b\xc7\x81"\xd4\xd0\x8a0\xd3@\x92\xe2c\xa2\xc6\xa6D\xea\x19\xeb\xa99'


class PublicKeyAdapter58(Adapter):
    def _decode(self, obj, context, path):
        # Convert list of 32 ints to bytes and then to Base58 string.
        return b58encode(bytes(obj)).decode("utf-8")

    def _encode(self, obj, context, path):
        # Convert Base58 string into a list of 32 ints.
        return list(b58decode(obj))


PublicKey58 = PublicKeyAdapter58(Array(32, Byte))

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




for shift in range(2000):

    AccountDiscriminator = Array(shift, U8)

    MeteoraPoolLayoutDAMM = CStruct(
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

    try:
        parsed = MeteoraPoolLayoutDAMM.parse(DATA_DECODED_BASE64)
        
    except:
        pass
        # print("Exception")
    else:
        if parsed["token_a_mint"] == "So11111111111111111111111111111111111111112":
            print("Token ", parsed["token_a_mint"], " found at ", shift, " shift")
            print("token_b_mint", parsed["token_b_mint"])
            print("oracle", b64decode(parsed["oracle"]))
            # print("token_a_vault", parsed["token_a_vault"])
            # print("token_b_vault", parsed["token_b_vault"])




 
