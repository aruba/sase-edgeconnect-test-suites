from api.common.utils import *
for mod, c in auto_find_module('api/cli/*.py'):
    exec('from {} import {}'.format(mod, c))
