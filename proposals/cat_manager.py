from pathlib import Path

from proposals.cat_common import Descriptor, Folders, Qid

prog_path = Path(__file__).parent

cat_path = prog_path / 'temp' / '.cat'
bak_path = prog_path / 'temp' / '.bak'
cfg_path = prog_path / 'temp' / '.cfg'
tmp_path = prog_path / 'temp' / '.tmp'

folders = Folders(cat_path, bak_path, cfg_path, tmp_path)


def request_data(dsc:Descriptor, folders: Folders):
    if dsc.preprocessor is not None:
        dsc.preprocessor(dsc, )
    if dsc.cat_rq is not None:
    pass

for dsc in Descriptor.dsc_obj_list:
    if dsc.rate_rq is not None:
        pass
    if dsc.grp_rq is not None:
        pass
    if dsc.cat_rq is not None:
        pass
    if dsc.ext_rq is not None:
        pass


