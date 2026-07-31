"""Declarative CatLAV settings for this application's catalog configuration."""

from catlav import CatLAVSettings

from .response_kinds import RESPONSE_KINDS


catlav_settings = CatLAVSettings(
    response_kinds=RESPONSE_KINDS,
    supplier_packages=("application.catalog_config.suppliers",),
)

__all__ = ["catlav_settings"]
