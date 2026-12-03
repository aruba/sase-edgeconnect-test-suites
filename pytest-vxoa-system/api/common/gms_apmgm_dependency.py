import os
import unittest
import logging
import sys
from conftest import assert_equal
from conftest import assert_not_equal
from conftest import assert_false
from conftest import assert_raises
from conftest import assert_true
from conftest import after_class
from conftest import before_class
from conftest import SkipTest
from conftest import time_out

from api.common.globals import GmsTestGlobals
from api.common.loaddrivedata import LoadDriveData
from api.common.recordsassert import *
from api.common.gmsdatabase import *
from api.common.utils import *
from api.common.sel import Sel
from api.common.gmsrestsession import *
from api.common.appliancerestsession import *
from api.common.appliancecli import *
from api.common.generatetraffic import *
from api.common.wanemcli import *
from api.common.portalrestsession import *

for mod, c in auto_find_module('api/gms/*.py'):
    exec('from {0} import {1} as {1}Gms'.format(mod, c))
    
for mod, c in auto_find_module('api/appliancemanager/*.py'):
    exec('from {0} import {1} as {1}Ap'.format(mod, c))
