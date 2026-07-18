from pathlib import Path

import truststore
from dotenv import dotenv_values

# Requests uses Windows trusted certificates, including the Norton HTTPS root.
truststore.inject_into_ssl()

from supplier import fetch_catalog_to_own
from supplier_config import mti

env_path = Path(__file__).resolve().parents[2] / "PyCat" / ".env"
secrets = dotenv_values(env_path)

products = fetch_catalog_to_own(
    mti.supplier_config,
    variables=secrets,
)

print(f"Products: {len(products)}")
print(products[:10])
