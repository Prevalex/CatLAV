#!

import datetime
from copy import copy
from alib.datetime_utils import get_datetime_stamp
from alib.uid import convert_str_to_hash
from alib.web_io import RqData, RqFallback
import cat_authentication as aut
import os

from cat_common import Qid, qid_cur, qid_cat, qid_grp, qid_ext, qid_nbu, Folders, Descriptor


def prepare_erc_data_request(rq_id:Qid, dsc:Descriptor, folders:Folders)->RqData|None:
    # Для erc - указываем путь к файлу добавочных категорий ERC_Add_Groups.csv - в папку .cfg

    erc_rq = dsc.get_rq_data(rq_id)

    if erc_rq is not None:
        if rq_id == qid_ext:
            erc_rq.uri = folders.cfg / erc_rq.uri
    return erc_rq


def prepare_mti_data_request(rq_id:Qid, dsc:Descriptor, folders:Folders):

    mti_rq = dsc.get_rq_data(rq_id)

    if mti_rq is not None:

        if mti_rq.qid == qid_cat:

            dt_stamp = datetime.datetime.now()
            head_time_stamp = get_datetime_stamp('dd', dt_stamp)
            key_stamp = head_time_stamp + 'PRICE' + aut.mti_id + aut.mti_key
            signature = convert_str_to_hash(key_stamp)

            if dsc.wh:
                mti_rq.dat = mti_rq.dat.format(time_stamp=head_time_stamp,
                                                company_id=aut.mti_id,
                                                signature=signature,
                                                warehouse_id=dsc.wh)
            else:
                mti_rq.dat = mti_rq.dat.format(time_stamp=head_time_stamp,
                                                company_id=aut.mti_id,
                                                signature=signature,
                                                warehouse_id=dsc.default_wh)
        elif mti_rq.qid == qid_ext:
            mti_rq.uri = folders.cfg / mti_rq.uri

    return mti_rq