from pathlib import Path
from alib.web_io import data_request
from alib.files import save_pydata_to_json_file, ensure_dir_exists

from proposals.cat_common import Descriptor, Folders, Qid
import proposals.cat_descriptors

prog_path = Path(__file__).parent

cat_path = prog_path / 'temp' / '.cat'
bak_path = prog_path / 'temp' / '.bak'
cfg_path = prog_path / 'temp' / '.cfg'
tmp_path = prog_path / 'temp' / '.tmp'

ensure_dir_exists(tmp_path)
ensure_dir_exists(cat_path)
ensure_dir_exists(bak_path)
ensure_dir_exists(cfg_path)

folders = Folders(cat=cat_path, bak=bak_path, cfg=cfg_path, tmp=tmp_path)


def get_data(rq_id:Qid, dsc:Descriptor, folders: Folders):

    if dsc.preprocessor is None:
        rq_data = dsc.get_rq_data(rq_id)
    else:
        rq_data = dsc.preprocessor(rq_id, dsc, folders)

    if rq_data:
        print(f'>>> {dsc.id}: {rq_id}')
        data = data_request(rq_data,timeout=120, dmp_path=folders.tmp)
        file = folders.cat / '.'.join([rq_id, dsc.id, 'json'])
        save_pydata_to_json_file(data, file)

for dsc in Descriptor.dsc_obj_list:
    if dsc.active:
        if dsc.cur_rq is not None:
            get_data(rq_id=dsc.cur_rq.qid, dsc=dsc, folders=folders)
        if dsc.grp_rq is not None:
            get_data(rq_id=dsc.grp_rq.qid, dsc=dsc, folders=folders)
        if dsc.cat_rq is not None:
            get_data(rq_id=dsc.cat_rq.qid, dsc=dsc, folders=folders)
        if dsc.ext_rq is not None:
            get_data(rq_id=dsc.ext_rq.qid, dsc=dsc, folders=folders)


