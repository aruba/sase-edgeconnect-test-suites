import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ssh,
    pytest.mark.test_018_mgmt_svcs_ssh_interfaces_different_zones
]
class TestMgmtSvcsSSHDifferentZones(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56520: Testcase to Verify SSH with lan interface in non-default VRF and not accessible via mgmt and other interfaces in default and other VRFs.
    features: management services
    author: rbaranwal
    """
    def init(self):
        self.interfaces = [self.dep_interfaces[1]]
        self.zones = [self.all_zones[0], self.all_zones[1]]
        self.vrfs = [self.all_segments[0]]
        self.wanemsession = createWanemCliSession()
        self.localtg1sess = createSpecificTgInfos([self.local_tg1], 'full')[0]["tgsess"]
        self.localtg2sess = createSpecificTgInfos([self.local_tg2], 'full')[0]["tgsess"]
        self.localtg3sess = createSpecificTgInfos([self.local_tg3], 'full')[0]["tgsess"]
        self.remotetg1sess = createSpecificTgInfos([self.remote_tg1], 'full')[0]["tgsess"]
        self.remotetg2sess = createSpecificTgInfos([self.remote_tg2], 'full')[0]["tgsess"]
        self.remotetg3sess = createSpecificTgInfos([self.remote_tg3], 'full')[0]["tgsess"]

    def test_018_mgmt_svcs_ssh_interfaces_different_zones(self):
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.interfaces[0]], only_vrf_update=True, vrfs=[self.vrfs[0]], zones=[self.zones[0]])
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.interfaces[0]], only_vrf_update=True, vrfs=[self.vrfs[0]], zones=[self.zones[1]])
        self.addSecurityPolicy_vrf(src_zone=self.zones[1], dst_zone=self.zones[0], src_segment=self.vrfs[0], dst_segment=self.vrfs[0], action="allow")
        self.updateMGMTServices(self.sp1['name'], sshd=self.interfaces[0])

        self.step.genStep('Verifying SSH to appliance lan0 interface in non-default vrf from remote tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verify_appliancelogin_from_tg(self.remotetg1sess, self.spb_lan0))

        # Creating the sessions for snapshot check later
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.allspsessions = []
        for sp in self.sps:
            self.allspsessions.append(ApplianceSession(sp))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.addSecurityPolicy_vrf(src_zone=self.zones[1], dst_zone=self.zones[0], src_segment=self.vrfs[0],
                                   dst_segment=self.vrfs[0], action="deny")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.wanemsession.close()
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()


