from pathlib import Path

import truststore
from dotenv import dotenv_values

# Requests uses Windows trusted certificates, including the Norton HTTPS root.
truststore.inject_into_ssl()

from application.settings import catlav  # noqa: E402

env_path = Path(__file__).with_name(".env")
secrets = dotenv_values(env_path)

products = catlav.fetch_and_map(
    "mti",
    "catalog",
    variables=secrets,
)

print(f"Products: {len(products)}")
print(products[:10])
