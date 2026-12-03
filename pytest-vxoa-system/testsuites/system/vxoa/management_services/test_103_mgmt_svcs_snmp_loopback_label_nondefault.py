import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmp,
    pytest.mark.test_103_mgmt_svcs_snmp_loopback_label_nondefault
]
class TestMgmtSvcsSNMPLoopbackLabelNonDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56523: Testcase to Verify SNMP with labeled loopback interface in non-default VRF and not accessible via mgmt and other interfaces in default and other VRFs.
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


    def test_103_mgmt_svcs_snmp_loopback_label_nondefault(self):
        self.add_loopback(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip,
                         mask=self.loopbackmask, label=self.loopbacklabelname, vrf=self.dep_vrfs[1])
        self.updateMGMTServices(self.sp1['name'], add_label=True, snmpd=self.loopbacklabelname)
        self.process_ipaddr = self.loopbackip
        self.process_port = '161'
        self.step.genStep('Verifying SNMPGET from appliance mgmt0 interface')
        assert_false(self.verifySnmpMgmtSvc(self.localtg2sess, self.sp1['mgmt_addr'], verify_flow=False))

        loopback_network = re.search(r'\d+.\d+', self.loopbackip).group() + ".0.0/16"
        self.localtg1sess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan0))
        time.sleep(5)
        self.tx_action = self.expected_tx_action[3]
        assert_true(self.verifySnmpMgmtSvc(self.localtg1sess, self.loopbackip))

        self.localtg2sess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan1))
        time.sleep(5)
        assert_false(self.verifySnmpMgmtSvc(self.localtg2sess, self.loopbackip, verify_flow=False))

        self.localtg3sess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan2))
        time.sleep(5)
        assert_false(self.verifySnmpMgmtSvc(self.localtg3sess, self.loopbackip, verify_flow=False))

        assert_false(self.verifySnmpMgmtSvc(self.localtg1sess, self.spb_lan0, verify_flow=False))
        assert_false(self.verifySnmpMgmtSvc(self.localtg2sess, self.spb_lan1, verify_flow=False))
        assert_false(self.verifySnmpMgmtSvc(self.localtg3sess, self.spb_lan2, verify_flow=False))

        assert_false(self.verifySnmpMgmtSvc(self.wanemsession, self.spb_wan0, verify_flow=False))

        assert_false(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan0, verify_flow=False))
        assert_false(self.verifySnmpMgmtSvc(self.remotetg2sess, self.spb_lan1, verify_flow=False))
        assert_false(self.verifySnmpMgmtSvc(self.remotetg3sess, self.spb_lan2, verify_flow=False))

        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpMgmtSvc(self.remotetg1sess, self.loopbackip))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.remove_loopback(sps=[self.sp1], interface=self.loopbackint)
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.disablesnmpv1v2v3(self.sp1)
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()
        self.wanemsession.close()
