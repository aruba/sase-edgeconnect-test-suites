import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
import session

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ssh,
    pytest.mark.test_017_mgmt_svcs_ssh_appliance_reboot_neg
]
class TestMgmtSvcsSSHApplianceRebootNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-xxxx: Negative Testcase to Verify SSH service with interfaces and label assignment in default and non-default VRF after reboot.
    features: management services
    author: rbaranwal
    """
    def init(self):
        self.wanemsession = createWanemCliSession()
        self.localtg1sess = createSpecificTgInfos([self.local_tg1], 'full')[0]["tgsess"]
        self.localtg2sess = createSpecificTgInfos([self.local_tg2], 'full')[0]["tgsess"]
        self.localtg3sess = createSpecificTgInfos([self.local_tg3], 'full')[0]["tgsess"]
        self.remotetg1sess = createSpecificTgInfos([self.remote_tg1], 'full')[0]["tgsess"]
        self.remotetg2sess = createSpecificTgInfos([self.remote_tg2], 'full')[0]["tgsess"]
        self.remotetg3sess = createSpecificTgInfos([self.remote_tg3], 'full')[0]["tgsess"]

    def reboot_appliance_from_tg(self, tgsession, applianceIP, username=None, password=None, timeout=20):
        if username is None:
            username = self.appliance_username
        if password is None:
            password = self.appliance_password
        self.step.genInfo('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                          % (password, username, applianceIP))
        tgsession.execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                          % (password, username, applianceIP), timeout=timeout)
        time.sleep(5)
        ret = tgsession.execute('en', timeout=timeout)
        self.step.genInfo("CLI: %s" % ret)
        if ' #' not in ret:
            assert False, "Login to appliance failed from tg"
        ret = tgsession.execute('wr mem', timeout=timeout)
        self.step.genInfo("CLI: %s" % ret)
        ret = tgsession.execute('reboot', timeout=timeout)
        self.step.genInfo("CLI: %s" % ret)
        if 'System shutdown initiated' not in ret and 'Rebooting' not in ret:
            assert False, "Could not reboot Appliance"
        self.step.genInfo("Waiting for appliance to reboot")
        time.sleep(120)

    def test_017_mgmt_svcs_ssh_appliance_reboot_neg(self):
        self.updateMGMTServices(self.sp1['name'], sshd="Data")
        try:
            ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
            assert_true(False, "Successful SSH on interface mgmt0")
        except Exception as e:
            assert_false(False)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verify_appliancelogin_from_tg(self.remotetg1sess, self.spb_lan0))
        self.step.genInfo("Rebooting Appliance")
        self.reboot_appliance_from_tg(self.remotetg1sess, self.spb_lan0)
        # Can not use method waitForAppliancesToReboot() here,
        # since management ip will be unreachable after appliance comes up.
        try:
            ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
            assert_true(False, "Successful SSH on interface mgmt0")
        except Exception as e:
            assert_false(False)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verify_appliancelogin_from_tg(self.remotetg1sess, self.spb_lan0))
        assert_false(self.verify_appliancelogin_from_tg(self.remotetg2sess, self.spb_lan1, verify_flow=False))

        # Creating the sessions for snapshot check later
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.allspsessions = []
        for sp in self.sps:
            self.allspsessions.append(ApplianceSession(sp))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.wanemsession.close()
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()
