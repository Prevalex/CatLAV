"""Declarative CatLAV settings for this application's catalog configuration."""

from catlav import CatLAVSettings

from .response_kinds import RESPONSE_KINDS


catlav_settings = CatLAVSettings(
    response_kinds=RESPONSE_KINDS,
    supplier_modules=(
        "catlav_recat_config.catalog_config.suppliers.asb",
        "catlav_recat_config.catalog_config.suppliers.erc",
        "catlav_recat_config.catalog_config.suppliers.mti",
        "catlav_recat_config.catalog_config.suppliers.muk",
    ),
)

__all__ = ["catlav_settings"]

