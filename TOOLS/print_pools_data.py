import yaml


POOLS_DATA_FILE = ".././pools/trending_pools_all_pages.yaml"



with open(POOLS_DATA_FILE, "r") as file:
    ALL_POOLS = yaml.safe_load(file)




    print(ALL_POOLS[0], "\n\n\n")



    print(ALL_POOLS[0]["relationships"]["dex"]["data"]["id"], "\n")
    print(ALL_POOLS[0]["attributes"]["address"])