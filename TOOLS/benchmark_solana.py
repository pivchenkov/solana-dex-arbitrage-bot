import time
from solana.rpc.api import Client

# Initialize Solana client
solana_client = Client("https://api.mainnet-beta.solana.com")

# Measure request latency
start_time = time.perf_counter()
response = solana_client.get_epoch_info()
end_time = time.perf_counter()

# Print latency result
print(f"Request latency: {end_time - start_time:.6f} seconds")
