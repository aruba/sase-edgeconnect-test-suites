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
    pytest.mark.TestSpirentBgpRoutesSupportedOnAdvtkEcxs
]
class TestSpirentBgpRoutesSupportedOnAdvtkEcxs(SystemVxoaSpirentBgpSupportTemp, TestCase):
    """
     Verify routes support on Advtk-ECXS.
    author: shchen
    """

    def init(self):
        self.sp_names = ['nss-advtk-ecxs']
        self.routerId = (lab_credentials.get('ip_0791'))
        self.wanIp = (lab_credentials.get('ip_0798'))
        self.wanemIp = (lab_credentials.get('ip_0797'))
        self.peer_ip = (lab_credentials.get('ip_0792'))
        self.spirent_adv_expected = ['28500', '0']
        self.cpu = '2'


    def systemVxoaSpirentBgpSupportTemp(self):
        self.sendTraffic()
        self.verifyFlow()
        self.configBgpPeer()
        self.verifyBgpLearnTime()
        self.verifyCpuAndBgpNum()
        self.verifyFlow()
        self.stopTraffic()

    def test_SpirentBgpRoutesSupportedOnAdvtkEcxs(self):
        self.systemVxoaSpirentBgpSupportTemp()