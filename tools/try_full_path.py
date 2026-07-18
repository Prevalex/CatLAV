from dotenv import dotenv_values

from supplier import fetch_catalog_to_own
from supplier_config import mti

secrets = dotenv_values(".env")

products = fetch_catalog_to_own(
    mti.supplier_config,
    variables=secrets,
)

print(products[:10])