from __future__ import annotations

import base64
import hashlib
from datetime import datetime
from typing import TYPE_CHECKING, Any, Mapping

from ...request_ids import RequestId
from ...response_kinds import ResponseKind

if TYPE_CHECKING:
    from catlav import RequestContext, RequestRule


MTI_CATALOG_XML = """<?xml version="1.0" encoding="UTF-8"?>
<request>
 <type>PRICE</type>
 <time>{time_stamp}</time>
 <company>{company_id}</company>
 <signature>{signature}</signature>
 <params>
  <store_id>{warehouse_id}</store_id>
  <display_variants>true</display_variants>
 </params>
</request>"""


def prepare_catalog_variables(context: RequestContext) -> Mapping[str, Any]:
    now = (context.now or datetime.now()).replace(microsecond=0)
    time_stamp = now.strftime("%Y.%m.%d %H:%M:%S")
    company_id = str(context.variables["mti_id"])
    key = str(context.variables["mti_key"])
    signature_source = time_stamp + "PRICE" + company_id + key
    signature = base64.b64encode(
        hashlib.sha1(signature_source.encode("utf-8")).digest()
    ).decode("utf-8")

    return {
        "time_stamp": time_stamp,
        "company_id": company_id,
        "signature": signature,
        "warehouse_id": context.warehouse
        or context.variables.get("mti_warehouse")
        or "W600",
    }


REQUESTS: dict[RequestId, RequestRule] = {
    RequestId.catalog: {
        "response_kind": ResponseKind.catalog,
        "source": "http",
        "method": "POST",
        "url": "{mti_catalog_url}",
        "response_format": "xml",
        "data": MTI_CATALOG_XML,
        "headers": {"Content-Type": "application/xml; charset=utf-8"},
        "required_variables": ("mti_id", "mti_key", "mti_catalog_url"),
        "prepare_variables": prepare_catalog_variables,
        "timeout": 120,
    },
    RequestId.groups: {
        "response_kind": ResponseKind.groups,
        "source": "http",
        "method": "GET",
        "url": "{mti_groups_url}",
        "response_format": "xml",
        "params": {
            "action": "getCatalog",
            "key": "{mti_categories_key}",
        },
        "required_variables": ("mti_categories_key", "mti_groups_url"),
        "timeout": 120,
    },
}

