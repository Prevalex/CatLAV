"""Runtime composition for CatApp."""

from catlav import CatLAV

from .catalog_config.settings import catlav_settings


catlav = CatLAV(catlav_settings)

__all__ = ["catlav"]
