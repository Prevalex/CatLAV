from pathlib import Path

import truststore
from dotenv import dotenv_values

# Requests uses Windows trusted certificates, including the Norton HTTPS root.
truststore.inject_into_ssl()

from application.settings import catlav

env_path = Path(__file__).resolve().parents[2] / "PyCat" / ".env"
secrets = dotenv_values(env_path)

products = catlav.fetch_catalog(
    "mti",
    variables=secrets,
)

print(f"Products: {len(products)}")
print(products[:10])
