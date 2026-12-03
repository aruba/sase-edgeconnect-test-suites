import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.test_168_mgmt_svcs_snmptrap_interfaces_different_zones
]
class TestMgmtSvcsSnmptrapInterfacesDifferentZones(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-59791: Testcase to Verify SNMP Trap with interfaces configured in different zones in default and non-default VRFs.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']
        self.interfaces = [self.dep_interfaces[1]]
        self.zones = [self.all_zones[0], self.all_zones[1]]
        self.vrfs = [self.all_segments[0]]

    def test_168_mgmt_svcs_snmptrap_interfaces_different_zones(self):
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.interfaces[0]], only_vrf_update=True,
                                           vrfs=[self.vrfs[0]], zones=[self.zones[0]])
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.interfaces[0]], only_vrf_update=True,
                                           vrfs=[self.vrfs[0]], zones=[self.zones[1]])
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs[0],
                                   dst_segment=self.vrfs[0], action="allow")
        self.updateMGMTServices(self.sp1['name'], snmpd=self.interfaces[0])
        self.source_ip = self.spb_lan0
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.tg_server['mgmt_addr']
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_false(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))


        # Configure snmptrap receiver via lan0 interface, configure tgb-eth1 as snmptrap receiver ip
        snmptrap_hostsess = createSpecificTgInfos([self.drive_data["local_tgs"][0]], 'full')[0]['tgsess']
        self.snmptrap_ip = self.local_tg1_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        # Configure snmptrap receiver via wan0 interface, configure tgd-eth1 as snmptrap receiver ip
        snmptrap_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.snmptrap_ip = self.remote_tg1_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))
        self.removeSnmpTrapReceiver(self.sp1)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs[0],
                                   dst_segment=self.vrfs[0], action="deny")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.removeSnmpTrapReceiver(self.sp1)