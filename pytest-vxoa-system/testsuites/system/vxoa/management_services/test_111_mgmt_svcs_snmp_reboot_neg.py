import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmp,
    pytest.mark.test_111_mgmt_svcs_snmp_reboot_neg
]
class TestMgmtSvcsSNMPRebootNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56513: Testcase to Verify SNMP with lan interface in default VRF and not accessible via mgmt and other interfaces in default and other VRFs.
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
        self.enablesnmpv1v2v3(self.sp1)

    def test_111_mgmt_svcs_snmp_reboot_neg(self):
        self.updateMGMTServices(self.sp1['name'], add_label=True, snmpd=self.dep_labels[1])
        self.process_ipaddr = self.spb_lan0
        self.process_port = '161'
        self.step.genStep('Verifying SNMPGET from appliance mgmt0 interface')
        assert_false(self.verifySnmpMgmtSvc(self.localtg2sess, self.sp1['mgmt_addr'], verify_flow=False))
        self.tx_action = self.expected_tx_action[3]
        assert_true(self.verifySnmpMgmtSvc(self.localtg1sess, self.spb_lan0))
        assert_false(self.verifySnmpMgmtSvc(self.localtg2sess, self.spb_lan1, verify_flow=False))
        assert_false(self.verifySnmpMgmtSvc(self.localtg3sess, self.spb_lan2, verify_flow=False))

        assert_false(self.verifySnmpMgmtSvc(self.wanemsession, self.spb_wan0, verify_flow=False))
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan0))
        assert_false(self.verifySnmpMgmtSvc(self.remotetg2sess, self.spb_lan1, verify_flow=False))
        assert_false(self.verifySnmpMgmtSvc(self.remotetg3sess, self.spb_lan2, verify_flow=False))

        self.rebootAppliance(self.sp1['name'])

        self.step.genStep('Verifying SNMPGET from appliance mgmt0 interface')
        assert_false(self.verifySnmpMgmtSvc(self.localtg2sess, self.sp1['mgmt_addr'], verify_flow=False))
        self.tx_action = self.expected_tx_action[3]
        assert_true(self.verifySnmpMgmtSvc(self.localtg1sess, self.spb_lan0))
        assert_false(self.verifySnmpMgmtSvc(self.localtg2sess, self.spb_lan1, verify_flow=False))
        assert_false(self.verifySnmpMgmtSvc(self.localtg3sess, self.spb_lan2, verify_flow=False))

        assert_false(self.verifySnmpMgmtSvc(self.wanemsession, self.spb_wan0, verify_flow=False))
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan0))
        assert_false(self.verifySnmpMgmtSvc(self.remotetg2sess, self.spb_lan1, verify_flow=False))
        assert_false(self.verifySnmpMgmtSvc(self.remotetg3sess, self.spb_lan2, verify_flow=False))



    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.disablesnmpv1v2v3(self.sp1)
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()
        self.wanemsession.close()


