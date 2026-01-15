from typing import get_origin, get_args
from dacite import from_dict, Config  # if it doesn't find dacite, then select the interpreter from the main_controller/venv/bin/python
import json, os

def load_json_as(base_dir, relative_path, typ, config: Config | None = None):
    with open(os.path.join(base_dir, relative_path), "r", encoding="utf-8") as f:
        data = json.load(f)

    cfg = config or Config(strict=True)
    origin = get_origin(typ)
    args = get_args(typ)

    if origin is list and isinstance(data, list):
        (elem_type,) = args
        return [from_dict(data_class=elem_type, data=item, config=cfg) for item in data]

    return from_dict(data_class=typ, data=data, config=cfg)
