"""Declarative CatLAV setup for this application's four suppliers."""

from catlav import CatLAV, CatLAVSettings

from .response_kinds import RESPONSE_KINDS


settings = CatLAVSettings(
    response_kinds=RESPONSE_KINDS,
    supplier_packages=("application.supplier_config",),
)
catlav = CatLAV(settings)

__all__ = ["catlav", "settings"]
