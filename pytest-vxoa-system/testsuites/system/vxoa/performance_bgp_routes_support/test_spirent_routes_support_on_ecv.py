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
    pytest.mark.TestSpirentBgpRoutesSupportedOnEcv
]
class TestSpirentBgpRoutesSupportedOnEcv(SystemVxoaSpirentBgpSupportTemp, TestCase):
    """
     Verify routes support on ECV.
    author: shchen
    """

    def init(self):
        self.sp_names = ['nss-ECV-Ciena3906A']
        self.routerId = (lab_credentials.get('ip_0790'))
        self.wanIp = (lab_credentials.get('ip_0796'))
        self.wanemIp = (lab_credentials.get('ip_0795'))
        self.peer_ip = (lab_credentials.get('ip_0792'))
        self.spirent_adv_expected = ['28500', '0']
        self.cpu = '6'

    def systemVxoaSpirentBgpSupportTemp(self):
        self.sendTraffic()
        self.verifyFlow()
        self.configBgpPeer()
        self.verifyBgpLearnTime()
        self.verifyCpuAndBgpNum()
        self.verifyFlow()
        self.stopTraffic()

    def test_SpirentBgpRoutesSupportedOnEcv(self):
        self.systemVxoaSpirentBgpSupportTemp()