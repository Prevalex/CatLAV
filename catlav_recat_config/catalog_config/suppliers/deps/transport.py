from __future__ import annotations

from typing import TYPE_CHECKING

from catlav_recat_config.catalog_config.request_ids import RequestId
from catlav_recat_config.catalog_config.response_kinds import ResponseKind

if TYPE_CHECKING:
    from catlav import RequestRule


REQUESTS: dict[RequestId, RequestRule] = {
    RequestId.catalog: {
        "response_kind": ResponseKind.catalog,
        "source": "file",
        "path": "{deps_catalog_file}",
        "response_format": "json",
        "required_variables": ('deps_catalog_file',),
    },
}

