import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.test_162_mgmt_svcs_snmptrap_inter_vrf
]
class TestMgmtSvcsSnmptrapInterVRF(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-59788: Testcase to Verify SNMP Trap with interfaces configured in different vrfs.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_162_mgmt_svcs_snmptrap_inter_vrf(self):
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
        self.updateMGMTServices(self.sp1['name'], snmpd="lan2")
        self.source_ip=self.spb_lan2


        self.addIntersegment_DNAT(src_segment='red', dst_segment='blue', dst_ip=self.remote_tg1_dpip+'/32')
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment='red',dst_segment='blue', action="allow")

        # Configure snmptrap receiver via wan0 interface, configure tgd-eth1 as snmptrap receiver ip
        snmptrap_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.snmptrap_ip = self.remote_tg1_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment='red', dst_segment='blue',
                                   action="deny")
        self.removeSnmpTrapReceiver(self.sp1)
