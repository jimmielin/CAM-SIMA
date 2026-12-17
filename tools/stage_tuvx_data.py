#!/usr/bin/env python3
"""
Assemble a TUV-x configuration and the data files it references into the
directory layout MUSICA configurations use in the run directory:

    <dest>/config.json
    <dest>/data/cross_sections/*.nc, <dest>/data/quantum_yields/*.nc, ...

The configuration file is the manifest: every string value containing
'/data/' (or starting with 'data/') names a file relative to the TUV-x
data directory. Files are copied from <tuvx-data>, the 'data' directory of
a TUV-x source tree whose version provides all of them.

Example, for a configuration whose paths start with
'musica_configurations/trop_strat_mam5_t1s1/tuvx/':

    stage_tuvx_data.py --config tuvx_config.json --tuvx-data tuv-x/data \\
        --dest $RUNDIR/musica_configurations/trop_strat_mam5_t1s1/tuvx
"""

import argparse
import json
import os
import shutil
import sys

_DATA_MARK = "data/"


def data_paths(node):
    """
    Return the data-relative paths ('cross_sections/O3_1.nc', ...) named by
    the string values of a parsed TUV-x configuration.

    >>> sorted(data_paths({"a": [{"file path": "x/y/data/cross_sections/O3_1.nc"}],
    ...                    "b": "data/quantum_yields/NO2_1.nc", "c": "base", "d": 4}))
    ['cross_sections/O3_1.nc', 'quantum_yields/NO2_1.nc']
    >>> data_paths({"name": "metadata/not a path"})
    set()
    """
    found = set()
    if isinstance(node, dict):
        for value in node.values():
            found |= data_paths(value)
    elif isinstance(node, list):
        for value in node:
            found |= data_paths(value)
    elif isinstance(node, str):
        if node.startswith(_DATA_MARK):
            found.add(node[len(_DATA_MARK):])
        elif "/" + _DATA_MARK in node:
            found.add(node.split("/" + _DATA_MARK, 1)[1])
    return found


def stage(config_file, tuvx_data, dest, link=False):
    """Copy (or link) the configuration and its data files into <dest>.
    Return the list of data files the TUV-x data directory lacks."""
    with open(config_file, encoding="utf-8") as cfg:
        paths = sorted(data_paths(json.load(cfg)))
    missing = [path for path in paths
               if not os.path.isfile(os.path.join(tuvx_data, path))]
    if missing:
        return paths, missing
    os.makedirs(dest, exist_ok=True)
    shutil.copyfile(config_file, os.path.join(dest, "config.json"))
    for path in paths:
        source = os.path.abspath(os.path.join(tuvx_data, path))
        target = os.path.join(dest, "data", path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if os.path.lexists(target):
            os.remove(target)
        if link:
            os.symlink(source, target)
        else:
            shutil.copyfile(source, target)
    return paths, missing


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", required=True, help="TUV-x configuration file")
    parser.add_argument("--tuvx-data", required=True,
                        help="'data' directory of a TUV-x source tree")
    parser.add_argument("--dest", required=True,
                        help="directory to fill, e.g. .../musica_configurations/<mechanism>/tuvx")
    parser.add_argument("--link", action="store_true",
                        help="symlink the data files instead of copying them")
    args = parser.parse_args()

    paths, missing = stage(args.config, args.tuvx_data, args.dest, link=args.link)
    if missing:
        print(f"ERROR: {len(missing)} of {len(paths)} data files are not in {args.tuvx_data}:",
              file=sys.stderr)
        for path in missing:
            print(f"  {path}", file=sys.stderr)
        print("Nothing was staged. Use the data directory of a TUV-x version that has them.",
              file=sys.stderr)
        return 1
    print(f"Staged config.json and {len(paths)} data files in {args.dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
