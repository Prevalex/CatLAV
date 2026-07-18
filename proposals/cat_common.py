from dataclasses import dataclass
from typing import Literal, get_args
from pathlib import Path
from typing import Callable
from copy import copy

from alib.introspection import inspect_location
from alib.web_io import RqData

Qid = Literal['cur','cat','grp','ext','nbu']

qid_cur:Qid = 'cur'   # query for currency rate
qid_cat:Qid  = 'cat'     # query for catalog data
qid_grp:Qid  = 'grp'     # query for category tree
qid_ext:Qid  = 'ext'     # query for extended catalog info
qid_nbu:Qid  = 'nbu'     # query for national bank official rate

@dataclass(slots=True, frozen=True)
class Folders:
    cat:Path
    bak:Path
    cfg:Path
    tmp: Path
    mask: str = "{qid}_{cat_id}_{date}.{ext}"


class Descriptor:
    dsc_obj_list = []

    def __init__(self,
                 active:bool = True,
                 mark: str = '',  # catalog name: 'erc','muk',...etc
                 wh: str = '',  # warehouse id
                 default_wh: str = '',  # default warehouse id (if wh=='')
                 cur_rq: RqData | None = None,  # data to request catalog rate
                 grp_rq: RqData|None = None,  # data to request groups (category tree)
                 cat_rq: RqData|None = None,  # data to request product catalog
                 ext_rq: RqData|None = None,  # data to request optional extended catalog info (if any)
                 preprocessor: Callable|None=None,
                 postprocessor: Callable|None=None,
                 ):

        self.active = active
        self.mark = mark.strip().upper()
        self.wh = wh.strip().upper()
        self.default_wh = default_wh.strip().upper()

        self.id = self.mark + wh_for_id(self.wh)

        self.cur_rq = cur_rq
        self.grp_rq = grp_rq
        self.cat_rq = cat_rq
        self.ext_rq = ext_rq

        self.preprocessor = preprocessor
        self.postprocessor = postprocessor

        self.dsc_obj_list.append(self)

    def get_rq_data(self, rq_id:Qid) -> RqData | None:
        if rq_id not in get_args(Qid):
            raise ValueError(f'invalid rq_id={repr(rq_id)}. Expected: {get_args(Qid)}')
        for rq_data in (self.cur_rq, self.grp_rq, self.cat_rq, self.ext_rq):
            if rq_data is not None and rq_data.qid == rq_id:
                return copy(rq_data)
        return None


def wh_for_id(warehouse_name):
    """ returns '' if warehouse is not provided, else wh prefixed with dot
        used to form a complete ID (mark.wh of just mark - MTI.W600 or MTI) """
    if warehouse_name == '':
        return warehouse_name
    else:
        return '.' + warehouse_name
