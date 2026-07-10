import datetime
from copy import copy
from alib.datetime_utils import get_datetime_stamp
from alib.uid import convert_str_to_hash
from alib.web_io import RqData, RqFallback
import cat_authentication as aut
import os

from cat_common import qid_cur, qid_cat, qid_grp, qid_ext, qid_nbu

def prepare_erc_data_request(self, rq_dic):
    # Для erc - указываем путь к файлу добавочных категорий ERC_Add_Groups.csv - в папку .cfg
    erc_rq = rq_dic.copy()
    if erc_rq.qid == qid_ext:
        erc_rq.uri = os.path.join(self.cfgs_dir, erc_rq.uri)
    return erc_rq


def prepare_mti_data_request(self, mti_rq_data:RqData):

    mti_rq = copy(mti_rq_data)

    if mti_rq.qid == qid_cat:

        dt_stamp = datetime.datetime.now()
        head_time_stamp = get_datetime_stamp('dd', dt_stamp)
        key_stamp = head_time_stamp + 'PRICE' + aut.mti_id + aut.mti_key
        signature = convert_str_to_hash(key_stamp)

        if self.dis_dsc.dis_wh:
            mti_rq.dat = mti_rq_data.dat.format(time_stamp=head_time_stamp,
                                                company_id=aut.mti_id,
                                                signature=signature,
                                                warehouse_id=self.dis_dsc.dis_wh)
        else:
            mti_rq.dat = mti_rq_data.dat.format(time_stamp=head_time_stamp,
                                                company_id=aut.mti_id,
                                                signature=signature,
                                                warehouse_id=self.dis_dsc.dis_default_wh)
    return mti_rq