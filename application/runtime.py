"""Runtime composition for the temporary CatLAV application."""

from catlav import CatLAV

from .catalog_config.settings import catlav_settings


catlav = CatLAV(catlav_settings)

__all__ = ["catlav"]
