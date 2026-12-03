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
    pytest.mark.TestSpirentBgpRoutesSupportedOnEcus
]
class TestSpirentBgpRoutesSupportedOnEcus(SystemVxoaSpirentBgpSupportTemp, TestCase):
    """
     Verify routes support on ECUS.
    author: shchen
    """

    def init(self):
        self.sp_names = ['nss-ecus']
        self.routerId = (lab_credentials.get('ip_0788'))
        self.wanIp = (lab_credentials.get('ip_0772'))
        self.wanemIp = (lab_credentials.get('ip_0773'))
        self.peer_ip = (lab_credentials.get('ip_0792'))
        self.spirent_adv_expected = ['28500', '0']
        self.cpu = '1'

    def systemVxoaSpirentBgpSupportTemp(self):
        self.sendTraffic()
        self.verifyFlow()
        self.configBgpPeer()
        self.verifyBgpLearnTime()
        self.verifyCpuAndBgpNum()
        self.verifyFlow()
        self.stopTraffic()

    def test_SpirentBgpRoutesSupportedOnEcus(self):
        self.systemVxoaSpirentBgpSupportTemp()

    def verifyBgpLearnTime(self):
        self.step.genStep("Start spirent Bgp.")
        # self.spirentInit(self.stc)
        start_tm = datetime.datetime.now()
        for num in range(1, 300):
            output = self.spsession_shell.execute('sc show subnet dump |grep "Route Table"')
            if self.spirent_adv_expected[0] in output.strip():
                end_tm = datetime.datetime.now()
                break
            else:
                time.sleep(20)
        total_tm = (end_tm-start_tm).seconds
        self.step.genInfo("Learn time: %s" % total_tm)

        self.step.genStep("Sleep 2s, Verify route high water mark alarm (28500)")
        time.sleep(2)
        for num in range(1, 10):
            ret1 = self.spsessions[0].execute('show alarms outstanding', timeout=60)
            if 'High water mark' in ret1.strip():
                break
            else:
                time.sleep(5)
        self.step.genInfo(ret1)
        high_water_alarm = False
        rows = ret1.split("\r\n")
        for i, alarm in enumerate(rows):
            alarm_s = alarm.strip()
            if 'Subnet table reached High water mark' in alarm_s:
                high_water_alarm = True
                break
        self.step.genInfo(high_water_alarm)
        assert_true(high_water_alarm)
