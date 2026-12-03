import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from StcPython import StcPython
import os
import sys
import random
import datetime,time

pytestmark = [
    pytest.mark.systemtest_vxoa_spirent_bgp_support,
    pytest.mark.TestSpirentBgpRoutesSupportedOnEclb
]
class TestSpirentBgpRoutesSupportedOnEclb(SystemVxoaSpirentBgpSupportTemp, TestCase):
    """
     Verify routes support on ECL-B.
    author: shchen
    """

    def init(self):
        self.sp_names = ['nss-ecl-b']
        self.routerId = (lab_credentials.get('ip_0785'))
        self.wanIp = (lab_credentials.get('ip_0778'))
        self.wanemIp = (lab_credentials.get('ip_0777'))
        self.peer_ip = (lab_credentials.get('ip_0792'))
        self.spirent_adv_expected = ['28500', '0']
        self.cpu = '23'

    def systemVxoaSpirentBgpSupportTemp(self):
        self.sendTraffic()
        self.verifyFlow()
        self.configBgpPeer()
        self.verifyBgpLearnTime()
        self.verifyCpuAndBgpNum()
        self.verifyFlow()
        self.stopTraffic()

    def test_SpirentBgpRoutesSupportedOnEclb(self):
        self.systemVxoaSpirentBgpSupportTemp()