import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp_vrf,
    pytest.mark.networking_vrrp,
    pytest.mark.test_verify_vrrp_code_coverage_send_signal_to_print_msg
]
class test_verify_vrrp_code_coverage_send_signal_to_print_msg(SystemVxoaVRRPTemp_2,TestCase):
    """
    VXOA-62240: Testcase to create a VRRP and send signal to print message
    Author: mchavda
    Testplan/Testcase numbers: Code_Coverage.xlsx/Word testplan/35
    Test steps:
    1. Configure ping ipsla and verify ipsla status up
    2. Verify ipsla-debug details
    """

    def test_verify_vrrp_code_coverage_send_signal_to_print_msg(self):
        self.step.genStep("Configure vrrp on ecvb")
        self.config_vrrp('128', self.vrrp_ip, self.sps[1],groupId=1)

        self.config_vrrp('130', self.vrrp_ip, self.sps[2],groupId=2)
        time.sleep(60)

        self.step.genStep("The mode of VRRP configured at the beginning is backup on ecvb,ecvc")
        time.sleep(30)
        content_ecvb = applianceGetBySp(RestURL.VRRP, sp=self.sps[1])[0]
        content_ecvc = applianceGetBySp(RestURL.VRRP, sp=self.sps[2])[0]
        mode_ecvb = content_ecvb['mode']
        mode_ecvc = content_ecvc['mode']
        assert_equal(mode_ecvb, 'master')
        assert_equal(mode_ecvc, 'master')
        time.sleep(10)

        self.vrrp_log = "vrrp.log"
        self.spsession_ecvb = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_ecvb)
        self.spsession_ecvb.execute("nohup tail -f /var/log/messages | grep 'VRRP:' > %s &" % self.vrrp_log)

        self.spsessions[1].execute("pm process redd send-signal SIGUSR1")

        self.spsession_ecvb.execute("killall -9 tail")
        log = self.spsession_ecvb.execute("cat %s" % self.vrrp_log)
        assert_true("VRRP:" in log)

    def tearDown(self):
        try:
            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[1])
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[2])
            self.spsession_ecvb.close()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


