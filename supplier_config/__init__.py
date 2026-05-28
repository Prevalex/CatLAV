from .asb import asb_config
from .erc import erc_config
from .mti import mti_config
from .muk import muk_config


supplier_configs = {
    "erc": erc_config,
    "mti": mti_config,
    "muk": muk_config,
    "asb": asb_config,
}


__all__ = [
    "asb_config",
    "erc_config",
    "mti_config",
    "muk_config",
    "supplier_configs",
]
