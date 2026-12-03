import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmp,
    pytest.mark.test_110_mgmt_svcs_snmp_inter_vrf
]
class TestMgmtSvcsSNMPInterVrf(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56520: Testcase to Verify SNMP v1,v2,v3 with interfaces configured in different vrfs.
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

    def test_110_mgmt_svcs_snmp_inter_vrf(self):
        self.addIntersegment_DNAT(src_segment=self.all_segments[0], dst_segment=self.all_segments[1],
                                  dst_ip=self.spb_lan2 + '/32')
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.all_segments[0],
                                   dst_segment=self.all_segments[1], action="allow")
        self.updateMGMTServices(self.sp1['name'], snmpd='lan2')
        self.process_ipaddr = self.spb_lan2
        self.process_port = '161'

        self.step.genStep('Verifying SNMP to appliance lan0 interface in non-default vrf from remote tg')
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpMgmtSvc(self.remotetg1sess, self.spb_lan2))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])
        self.disablesnmpv1v2v3(self.sp1)
        self.localtg1sess.close()
        self.localtg2sess.close()
        self.localtg3sess.close()
        self.remotetg1sess.close()
        self.remotetg2sess.close()
        self.remotetg3sess.close()
        self.wanemsession.close()
