from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp
from templates.vxoa.system_vxoa_vrf_static_route_subsh_temp import SystemVxoaVRFStaticRouteSubshTemp 
from api.common.vrcli import *


import ipaddress
# import re
# from __future__ import unicode_literals


class SystemVxoaVrfMulticast2Temp(SystemVxoaMulticast2Temp, SystemVxoaVRFStaticRouteSubshTemp, FlowsHelpers):
    """
    This is a template for vrf support for multicast over sdwan fabric testcases.
    author: lab_user
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        SystemVxoaMulticast2Temp.setUp(self)
        self.vrfs = self.drive_data['dep_vrfs']


