from __future__ import annotations

from .mapping import asb_to_own
from .schema import ASB_FIELDS, TAG, AsbKey, asb_descriptor

asb_config = {
    "name": "ASB",
    # ASB request errors are handled at the requests layer, not inside catalog JSON.
    "error": None,
    "cat": {
        "kind": "items",
        "path": "$.CONTENT.PRICES.PRICE[*]",
    },
    "grp": None,
}
