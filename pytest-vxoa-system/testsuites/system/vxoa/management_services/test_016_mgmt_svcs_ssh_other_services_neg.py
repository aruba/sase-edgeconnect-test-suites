import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ssh,
    pytest.mark.test_016_mgmt_svcs_ssh_other_services_neg
]
class TestMgmtSvcsSSHAnyDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56526: Negative Testcase to Verify SSH is not affected by changing the src interface of other management services.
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

    def test_016_mgmt_svcs_ssh_other_services_neg(self):

        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.step.genStep('Verify SSH to appliance mgmt0 interface')
        try:
            ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
            assert_true(True)
        except Exception as e:
            assert_true(False, "Failed SSH on interface mgmt0")
        self.step.genStep('Verifying SSH to appliance lan0 interface in non-default vrf from local tg')
        assert_false(self.verify_appliancelogin_from_tg(self.localtg1sess, self.spb_lan0, verify_flow=False)) # red vrf
        self.step.genStep('Verifying SSH to appliance lan1 interface in default vrf from local tg')
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verify_appliancelogin_from_tg(self.localtg2sess, self.spb_lan1)) # default
        self.step.genStep('Verifying SSH to appliance lan2 interface in non-default vrf from local tg')
        assert_false(self.verify_appliancelogin_from_tg(self.localtg3sess, self.spb_lan2, verify_flow=False)) # blue vrf
        self.step.genStep('Verifying SSH to appliance wan0 interface from wanem')
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verify_appliancelogin_from_tg(self.wanemsession, self.spb_wan0))
        self.step.genStep('Verifying SSH to appliance lan0 interface in non-default vrf from remote tg')
        assert_false(self.verify_appliancelogin_from_tg(self.remotetg1sess, self.spb_lan0, verify_flow=False)) # red vrf
        self.step.genStep('Verifying SSH to appliance lan1 interface in default vrf from remote tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verify_appliancelogin_from_tg(self.remotetg2sess, self.spb_lan1)) # default
        self.step.genStep('Verifying SSH to appliance lan2 interface in non-default vrf from remote tg')
        assert_false(self.verify_appliancelogin_from_tg(self.remotetg3sess, self.spb_lan2, verify_flow=False))

        self.updateMGMTServices(self.sp1['name'], netflowd="lan0", ntpd="lan2", snmpd="wan0", syslogd="any")

        self.step.genStep('Verify SSH to appliance mgmt0 interface')
        try:
            ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
            assert_true(True)
        except Exception as e:
            assert_true(False, "Failed SSH on interface mgmt0")
        self.step.genStep('Verifying SSH to appliance lan0 interface in non-default vrf from local tg')
        assert_false(self.verify_appliancelogin_from_tg(self.localtg1sess, self.spb_lan0, verify_flow=False)) # red vrf
        self.step.genStep('Verifying SSH to appliance lan1 interface in default vrf from local tg')
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verify_appliancelogin_from_tg(self.localtg2sess, self.spb_lan1)) # default
        self.step.genStep('Verifying SSH to appliance lan2 interface in non-default vrf from local tg')
        assert_false(self.verify_appliancelogin_from_tg(self.localtg3sess, self.spb_lan2, verify_flow=False)) # blue vrf
        self.step.genStep('Verifying SSH to appliance wan0 interface from wanem')
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verify_appliancelogin_from_tg(self.wanemsession, self.spb_wan0))
        self.step.genStep('Verifying SSH to appliance lan0 interface in non-default vrf from remote tg')
        assert_false(self.verify_appliancelogin_from_tg(self.remotetg1sess, self.spb_lan0, verify_flow=False)) # red vrf
        self.step.genStep('Verifying SSH to appliance lan1 interface in default vrf from remote tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verify_appliancelogin_from_tg(self.remotetg2sess, self.spb_lan1)) # default
        self.step.genStep('Verifying SSH to appliance lan2 interface in non-default vrf from remote tg')
        assert_false(self.verify_appliancelogin_from_tg(self.remotetg3sess, self.spb_lan2, verify_flow=False))

        # Creating the sessions for snapshot check later
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.allspsessions = []
        for sp in self.sps:
            self.allspsessions.append(ApplianceSession(sp))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any", node="any",
                                ntpd="any", snmpd="any", syslogd="any", sshd="any")
        self.wanemsession.close()
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()
