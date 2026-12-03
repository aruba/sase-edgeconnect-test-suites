import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmp,
    pytest.mark.test_104_mgmt_svcs_snmp_lan0_edit_vrf_neg
]
class TestMgmtSvcsSNMPLan0EditVrfNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56524: Negative Testcase to Verify SNMP with changing the VRF on the interface it was assigned.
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

    def test_104_mgmt_svcs_snmp_lan0_edit_vrf_neg(self):
        self.updateMGMTServices(self.sp1['name'], snmpd=self.dep_interfaces[1])
        self.process_ipaddr = self.spb_lan0
        self.process_port = '161'
        self.step.genStep('Verifying SNMPGET from appliance mgmt0 interface')
        assert_false(self.verifySnmpMgmtSvc(self.localtg2sess, self.sp1['mgmt_addr'], verify_flow=False))

        self.step.genStep('Verifying SNMP to appliance lan0 interface in non-default vrf from remote tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan0))

        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=["Default"], only_vrf_update=True)

        self.step.genStep('Verifying SNMP to appliance lan0 interface in non-default vrf from local tg')
        assert_false(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan0, verify_flow=False))

        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        time.sleep(30)
        self.step.genStep('Verifying SNMP to appliance lan0 interface in non-default vrf from local tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan0))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.disablesnmpv1v2v3(self.sp1)
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()
        self.wanemsession.close()
