import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmp,
    pytest.mark.test_091_mgmt_svcs_snmp_any_default
]
class TestMgmtSvcsSNMPAnyDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56511: Testcase to Verify SNMP v1,v2,v3 with any interface in default VRF and not accessible through interfaces in other VRFs.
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

    def test_091_mgmt_svcs_snmp_any_default(self):
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.process_ipaddr = '0.0.0.0'
        self.process_port = '161'
        assert_true(self.verifySnmpMgmtSvc(self.localtg2sess, self.sp1['mgmt_addr'], verify_flow=False))


        assert_false(self.verifySnmpMgmtSvc(self.localtg1sess, self.spb_lan0, verify_flow=False))  # red vrf

        assert_true(self.verifySnmpMgmtSvc(self.localtg2sess, self.spb_lan1, verify_flow=False))  # default

        assert_false(self.verifySnmpMgmtSvc(self.localtg3sess, self.spb_lan2, verify_flow=False))  # blue vrf

        assert_true(self.verifySnmpMgmtSvc(self.wanemsession, self.spb_wan0, verify_flow=False))

        assert_false(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan0, verify_flow=False))  # red vrf

        assert_true(self.verifySnmpMgmtSvc(self.remotetg2sess, self.spb_lan1, verify_flow=False))  # default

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

