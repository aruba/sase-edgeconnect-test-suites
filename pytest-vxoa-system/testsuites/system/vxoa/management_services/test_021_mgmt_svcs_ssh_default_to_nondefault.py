import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ssh,
    pytest.mark.test_021_mgmt_svcs_ssh_default_to_nondefault
]
class TestMgmtSvcsSSHDefaulttoNonDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56513: Testcase to Verify SSH with lan interface in default VRF and not accessible via mgmt and other interfaces in default and other VRFs.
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

    def test_021_mgmt_svcs_ssh_default_to_nondefault(self):
        self.updateMGMTServices(self.sp1['name'], sshd=self.dep_interfaces[2])
        self.step.genStep('Verifying SSH to appliance mgmt0 interface')
        try:
            ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
            assert_true(False, "Successful SSH on interface mgmt0")
        except Exception as e:
            assert_false(False)
        self.step.genStep('Verifying SSH to appliance lan0 interface in non-default vrf from local tg')
        assert_false(self.verify_appliancelogin_from_tg(self.localtg1sess, self.spb_lan0, verify_flow=False))
        self.step.genStep('Verifying SSH to appliance lan1 interface in default vrf from local tg')
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verify_appliancelogin_from_tg(self.localtg2sess, self.spb_lan1))
        self.step.genStep('Verifying SSH to appliance wan0 interface from wanem')
        assert_false(self.verify_appliancelogin_from_tg(self.wanemsession, self.spb_wan0, verify_flow=False))
        self.step.genStep('Verifying SSH to appliance lan1 interface in default vrf from remote tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verify_appliancelogin_from_tg(self.remotetg2sess, self.spb_lan1))


        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[2]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[2]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        time.sleep(90)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verify_appliancelogin_from_tg(self.localtg2sess, self.spb_lan1))
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verify_appliancelogin_from_tg(self.remotetg2sess, self.spb_lan1))

        # Creating the sessions for snapshot check later
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.allspsessions = []
        for sp in self.sps:
            self.allspsessions.append(ApplianceSession(sp))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[2]],
                                           vrfs=["Default"], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[2]],
                                           vrfs=["Default"], only_vrf_update=True)
        self.wanemsession.close()
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()


