from tabulate import tabulate
# from solana.publickey import PublicKey
import base58
from construct import Adapter, Array, Byte
from borsh_construct import CStruct, U8, U16, U64, U128, I32


class PublicKeyAdapter(Adapter):
    def _decode(self, obj, context, path):
        return base58.b58encode(bytes(obj)).decode("utf-8")

    def _encode(self, obj, context, path):
        return list(base58.b58decode(obj))


PublicKey58 = PublicKeyAdapter(Array(32, Byte))
AccountDiscriminator = Array(8, U8)


PumpswapPoolLayout = CStruct(
    "account_discriminator"           / AccountDiscriminator,
    "pool_bump"                       / U8,
    "index"                           / U16,
    "creator"                         / PublicKey58,
    "token_a_mint"                    / PublicKey58,
    "token_b_mint"                    / PublicKey58,
    "lp_mint"                         / PublicKey58,
    "token_a_vault"                   / PublicKey58,
    "token_b_vault"                   / PublicKey58,
    "lp_supply"                       / U64,
    "coin_creator"                    / PublicKey58,
)


async def extract_data_pumpswap(data_decoded):
    try:
        result = PumpswapPoolLayout.parse(data_decoded)
    except:
        return False
    else:
        return result



def main():
    pass


if __name__ == "__main__":
    main()