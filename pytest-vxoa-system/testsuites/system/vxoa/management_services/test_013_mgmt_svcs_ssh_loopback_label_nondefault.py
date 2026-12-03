import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_ssh,
    pytest.mark.test_013_mgmt_svcs_ssh_loopback_label_nondefault
]
class TestMgmtSvcsSSHLoopbackLabelNonDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56523: Testcase to Verify SSH with labeled loopback interface in non-default VRF and not accessible via mgmt and other interfaces in default and other VRFs.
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

    def test_013_mgmt_svcs_ssh_loopback_label_nondefault(self):
        self.add_loopback(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip,
                         mask=self.loopbackmask, label=self.loopbacklabelname, vrf=self.dep_vrfs[1], zone="Default")
        self.updateMGMTServices(self.sp1['name'], add_label=True, sshd=self.loopbacklabelname)
        try:
            ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
            assert_true(False, "Successful SSH on interface mgmt0")
        except Exception as e:
            assert_false(False)
        loopback_network = re.search(r'\d+.\d+', self.loopbackip).group() + ".0.0/16"
        self.localtg1sess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan0))
        time.sleep(5)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verify_appliancelogin_from_tg(self.localtg1sess, self.loopbackip))

        self.localtg2sess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan1))
        time.sleep(5)
        assert_false(self.verify_appliancelogin_from_tg(self.localtg2sess, self.loopbackip, verify_flow=False))

        self.localtg3sess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan2))
        time.sleep(5)
        assert_false(self.verify_appliancelogin_from_tg(self.localtg3sess, self.loopbackip, verify_flow=False))

        assert_false(self.verify_appliancelogin_from_tg(self.localtg1sess, self.spb_lan0, verify_flow=False))
        assert_false(self.verify_appliancelogin_from_tg(self.localtg2sess, self.spb_lan1, verify_flow=False))
        assert_false(self.verify_appliancelogin_from_tg(self.localtg3sess, self.spb_lan2, verify_flow=False))

        assert_false(self.verify_appliancelogin_from_tg(self.wanemsession, self.spb_wan0, verify_flow=False))

        assert_false(self.verify_appliancelogin_from_tg(self.remotetg1sess, self.spb_lan0, verify_flow=False))
        assert_false(self.verify_appliancelogin_from_tg(self.remotetg2sess, self.spb_lan1, verify_flow=False))
        assert_false(self.verify_appliancelogin_from_tg(self.remotetg3sess, self.spb_lan2, verify_flow=False))
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verify_appliancelogin_from_tg(self.remotetg1sess, self.loopbackip))

        # Creating the sessions for snapshot check later
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.allspsessions = []
        for sp in self.sps:
            self.allspsessions.append(ApplianceSession(sp))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.remove_loopback(sps=[self.sp1], interface=self.loopbackint)
        self.updateMGMTServices(self.sp1['name'], sshd="any")
        self.wanemsession.close()
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()

