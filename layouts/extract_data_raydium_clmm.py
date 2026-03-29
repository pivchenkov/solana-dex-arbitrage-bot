import base58
from construct import Bytes, Array, Adapter, Byte
from borsh_construct import CStruct, U8, U16, U32, U64, U128
from tabulate import tabulate

# ----------------------------------------------------------------------
# PublicKey Adapter: Converts an array of 32 bytes into a Base58 string.
# ----------------------------------------------------------------------
class PublicKeyAdapter58(Adapter):
    def _decode(self, obj, context, path):
        # Convert list of 32 ints to bytes and then to Base58 string.
        return base58.b58encode(bytes(obj)).decode("utf-8")

    def _encode(self, obj, context, path):
        # Convert Base58 string into a list of 32 ints.
        return list(base58.b58decode(obj))


PublicKey58 = PublicKeyAdapter58(Array(32, Byte))
AccountDiscriminator = Array(8, U8)


RaydiumPoolLayoutCLMM = CStruct(
"account_discriminator"           / AccountDiscriminator,

"amm_config"                      / PublicKey58,
"pool_creator"                    / PublicKey58,
"token_a_vault"                   / PublicKey58,
"token_b_vault"                   / PublicKey58,
"lp_mint"                         / PublicKey58,
"token_a_mint"                    / PublicKey58,
"token_b_mint"                    / PublicKey58,
"token_a_program"                 / PublicKey58,
"token_b_program"                 / PublicKey58,
"observation_key"                 / PublicKey58,
"auth_bump"                       / U8,
"status"                          / U8,
"lp_mint_decimals"                / U8,
"mint_a_decimals"                 / U8,
"mint_b_decimals"                 / U8,
"lp_supply"                       / U64,
"protocol_fees_token_a"           / U64,
"protocol_fees_token_b"           / U64,
"fund_fees_token_a"               / U64,
"fund_fees_token_b"               / U64,
"open_time"                       / U64,
"recent_epoch"                    / U64,
"padding"                         / Array(31, U64),
)


async def extract_data_raydium_clmm(data_decoded):
    try:
        result = RaydiumPoolLayoutCLMM.parse(data_decoded)
    except:
        return False
    else:
        return result


def main():
    pass


if __name__ == "__main__":
    main()