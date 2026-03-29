
import base58
from construct import Bytes, Array, Adapter, Byte
from borsh_construct import CStruct, U8, U16, U32, U64, U128
from tabulate import tabulate


class PublicKeyAdapter58(Adapter):
    def _decode(self, obj, context, path):
        # Convert list of 32 ints to bytes and then to Base58 string.
        return base58.b58encode(bytes(obj)).decode("utf-8")

    def _encode(self, obj, context, path):
        # Convert Base58 string into a list of 32 ints.
        return list(base58.b58decode(obj))


PublicKey58 = PublicKeyAdapter58(Array(32, Byte))
AccountDiscriminator = Array(0, U8)

RaydiumPoolLayout = CStruct(
"account_discriminator"           / AccountDiscriminator,
# "accountType"                     / U64,
# "status"                          / U64,
# "nonce"                           / U64,
# "maxOrder"                        / U64,
## THAT IS THE 0 SHIFT POINT
"depth"                           / U64,
"baseDecimal"                     / U64,
"quoteDecimal"                    / U64,
"state"                           / U64,
"resetFlag"                       / U64,
"minSize"                         / U64,
"volMaxCutRatio"                  / U64,
"amountWaveRatio"                 / U64,
"baseLotSize"                     / U64,
"quoteLotSize"                    / U64,
"minPriceMultiplier"              / U64,
"maxPriceMultiplier"              / U64,
"systemDecimalsValue"             / U64,
"abortTradeFactor"                / U64,
"priceTickMultiplier"             / U64,
"priceTick"                       / U64,

# # FEES
"minSeparateNumerator"            / U64,
"minSeparateDenominator"          / U64,
"tradeFeeNumerator"               / U64,
"tradeFeeDenominator"             / U64,
"pnlNumerator"                    / U64,
"pnlDenominator"                  / U64,
"swapFeeNumerator"                / U64,
"swapFeeDenominator"              / U64,

# # OUTPUT DATA
"baseNeedTakePnl"                 / U64,
"quoteNeedTakePnl"                / U64,
"quoteTotalPnl"                   / U64,
"baseTotalPnl"                    / U64,
"poolOpenTime"                    / U64,
"punishPcAmount"                  / U64,
"punishCoinAmount"                / U64,
"orderbookToInitTime"             / U64,
"swapBaseInAmount"                / U128,
"swapQuoteOutAmount"              / U128,
"swapQuoteInAmount"               / U128,
"swapBaseOutAmount"               / U128,
"swapQuote2BaseFee"               / U64,
"swapBase2QuoteFee"               / U64,

"token_a_vault"                   / PublicKey58,
"token_b_vault"                   / PublicKey58,
"token_a_mint"                    / PublicKey58,
"token_b_mint"                    / PublicKey58,
"lpMint"                          / PublicKey58,

"modelDataAccount"                / PublicKey58,
"openOrders"                      / PublicKey58,
"marketId"                        / PublicKey58,
"marketProgramId"                 / PublicKey58,
"targetOrders"                    / PublicKey58,
"owner"                           / PublicKey58,
# "padding"                         / Array(64, U64),
)


async def extract_data_raydium_v4(data_decoded):
    try:
        result = RaydiumPoolLayout.parse(data_decoded)
    except:
        return False
    else:
        return result


def main():
    pass


if __name__ == "__main__":
    main()