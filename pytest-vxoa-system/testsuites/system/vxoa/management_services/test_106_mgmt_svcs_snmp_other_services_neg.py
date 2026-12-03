import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmp,
    pytest.mark.test_106_mgmt_svcs_snmp_other_services_neg
]
class TestMgmtSvcsSNMPAnyDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56526: Negative Testcase to Verify SNMP is not affected by changing the src interface of other management services.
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


    def test_106_mgmt_svcs_snmp_other_services_neg(self):

        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.process_ipaddr = '0.0.0.0'
        self.process_port = '161'
        self.step.genStep('Verifying SNMPGET from appliance mgmt0 interface')
        assert_true(self.verifySnmpMgmtSvc(self.localtg2sess, self.sp1['mgmt_addr'], verify_flow=False))

        self.step.genStep('Verifying SNMP to appliance lan0 interface in non-default vrf from local tg')
        assert_false(self.verifySnmpMgmtSvc(self.localtg1sess, self.spb_lan0, verify_flow=False)) # red vrf
        self.step.genStep('Verifying SNMP to appliance lan1 interface in default vrf from local tg')
        self.tx_action=self.expected_tx_action[3]
        assert_true(self.verifySnmpMgmtSvc(self.localtg2sess, self.spb_lan1)) # default
        self.step.genStep('Verifying SNMP to appliance lan2 interface in non-default vrf from local tg')
        assert_false(self.verifySnmpMgmtSvc(self.localtg3sess, self.spb_lan2, verify_flow=False)) # blue vrf
        self.step.genStep('Verifying SNMP to appliance wan0 interface from wanem')
        self.tx_action=self.expected_tx_action[1]
        assert_true(self.verifySnmpMgmtSvc(self.wanemsession, self.spb_wan0))
        self.step.genStep('Verifying SNMP to appliance lan0 interface in non-default vrf from remote tg')
        assert_false(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan0, verify_flow=False)) # red vrf
        self.step.genStep('Verifying SNMP to appliance lan1 interface in default vrf from remote tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpMgmtSvc(self.remotetg2sess, self.spb_lan1)) # default
        self.step.genStep('Verifying SNMP to appliance lan2 interface in non-default vrf from remote tg')
        assert_false(self.verifySnmpMgmtSvc(self.remotetg3sess, self.spb_lan2, verify_flow=False))

        self.updateMGMTServices(self.sp1['name'], netflowd="lan0", node="any",
                                ntpd="lan2", sshd="any", syslogd="wan0")

        self.step.genStep('Verifying SNMPGET from appliance mgmt0 interface')
        assert_true(self.verifySnmpMgmtSvc(self.localtg2sess, self.sp1['mgmt_addr'], verify_flow=False))

        self.step.genStep('Verifying SNMP to appliance lan0 interface in non-default vrf from local tg')
        assert_false(self.verifySnmpMgmtSvc(self.localtg1sess, self.spb_lan0, verify_flow=False)) # red vrf
        self.step.genStep('Verifying SNMP to appliance lan1 interface in default vrf from local tg')
        self.tx_action = self.expected_tx_action[3]
        assert_true(self.verifySnmpMgmtSvc(self.localtg2sess, self.spb_lan1)) # default
        self.step.genStep('Verifying SNMP to appliance lan2 interface in non-default vrf from local tg')
        assert_false(self.verifySnmpMgmtSvc(self.localtg3sess, self.spb_lan2, verify_flow=False)) # blue vrf
        self.step.genStep('Verifying SNMP to appliance wan0 interface from wanem')
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifySnmpMgmtSvc(self.wanemsession, self.spb_wan0))
        self.step.genStep('Verifying SNMP to appliance lan0 interface in non-default vrf from remote tg')
        assert_false(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan0, verify_flow=False)) # red vrf
        self.step.genStep('Verifying SNMP to appliance lan1 interface in default vrf from remote tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpMgmtSvc(self.remotetg2sess, self.spb_lan1)) # default
        self.step.genStep('Verifying SNMP to appliance lan2 interface in non-default vrf from remote tg')
        assert_false(self.verifySnmpMgmtSvc(self.remotetg3sess, self.spb_lan2, verify_flow=False))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any", node="any",
                                ntpd="any", snmpd="any", syslogd="any", sshd="any")
        self.disablesnmpv1v2v3(self.sp1)
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()
        self.wanemsession.close()