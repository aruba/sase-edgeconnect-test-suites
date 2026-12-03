import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.test_172_mgmt_kill_mgmtd_process
]
class TestMgmtSvcsCliConfigMgmtIp(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-62238: Testcase to kill mgmtd process
    Author: mchavda
    Testplan/Testcase numbers: Code_Coverage.xlsx/Word testplan/30
    Test steps:
    1. restart mgmtd pm process on sp1
    """
    def test_172_mgmt_kill_mgmtd_process(self):
        self.showMgmtIp(self.sp1['name'])
        spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(spsession_shell)
        spsession_shell.execute("sc pm process mgmtd restart")
        time.sleep(20)
        self.allspsessions = list()
        for sp in self.sps:
            self.allspsessions.append(ApplianceSession(sp))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(spsession_shell)
        log = spsession_shell.execute('grep -rn "Lost connection to mgmtd" /var/log/messages')
        self.step.genInfo(log)
        assert_true("Lost connection to mgmtd" in log)
