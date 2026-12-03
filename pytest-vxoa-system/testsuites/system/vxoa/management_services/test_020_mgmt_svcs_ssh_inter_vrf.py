import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ssh,
    pytest.mark.test_020_mgmt_svcs_ssh_inter_vrf
]
class TestMgmtSvcsSSHInterVrf(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56520: Testcase to Verify SSH with lan interface in non-default VRF and not accessible via mgmt and other interfaces in default and other VRFs.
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

    def test_020_mgmt_svcs_ssh_inter_vrf(self):
        self.addIntersegment_DNAT(src_segment=self.all_segments[0], dst_segment=self.all_segments[1],
                                  dst_ip=self.spb_lan2 + '/32')
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.all_segments[0],
                                   dst_segment=self.all_segments[1], action="allow")
        self.updateMGMTServices(self.sp1['name'], sshd='lan2')

        self.step.genStep('Verifying SSH to appliance lan0 interface in non-default vrf from remote tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verify_appliancelogin_from_tg(self.remotetg1sess, self.spb_lan2))

        # Creating the sessions for snapshot check later
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.allspsessions = []
        for sp in self.sps:
            self.allspsessions.append(ApplianceSession(sp))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.all_segments[0],
                                   dst_segment=self.all_segments[1], action="deny")
        self.wanemsession.close()
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()


