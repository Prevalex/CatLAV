"""Declarative CatLAV setup for this application's four suppliers."""

from catlav import CatLAV, CatLAVSettings


settings = CatLAVSettings(
    supplier_packages=("application.supplier_config",),
)
catlav = CatLAV(settings)

__all__ = ["catlav", "settings"]

