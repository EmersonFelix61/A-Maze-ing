#!/usr/bin/env python3

import sys


def catch_path() -> None:
    with open(sys.argv[1]) as config:
        content = config.read()
    print(content)
    
catch_path()
