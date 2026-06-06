from . import asb, erc, mti, muk


supplier_configs = {
    "erc": erc.supplier_config,
    "mti": mti.supplier_config,
    "muk": muk.supplier_config,
    "asb": asb.supplier_config,
}


__all__ = [
    "asb",
    "erc",
    "mti",
    "muk",
    "supplier_configs",
]
