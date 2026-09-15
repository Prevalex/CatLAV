from pathlib import Path

import truststore
from dotenv import dotenv_values

from catlav_recat_config.catalog_config.request_ids import RequestId

# Requests uses Windows trusted certificates, including the Norton HTTPS root.
truststore.inject_into_ssl()

from catlav_recat_config.runtime import catlav  # noqa: E402

env_path = Path(__file__).with_name(".env")
secrets = dotenv_values(env_path)

products = catlav.fetch_and_map(
    "mti",
    RequestId.catalog,
    variables=secrets,
)

print(f"Products: {len(products)}")
print(products[:10])
