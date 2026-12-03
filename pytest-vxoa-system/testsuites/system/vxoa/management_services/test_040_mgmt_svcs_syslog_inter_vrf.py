import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.test_040_mgmt_svcs_syslog_inter_vrf
]
class TestMgmtSvcsSyslogInterVRF(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57611: Testcase to Verify syslog with inter VRF configuration.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']
        self.interfaces = [self.dep_interfaces[3]]
        self.zones = [self.all_zones[0], self.all_zones[1]]
        self.vrfs = [self.all_segments[0], self.all_segments[1]]

    def test_040_mgmt_svcs_syslog_inter_vrf(self):
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
        self.updateMGMTServices(self.sp1['name'], syslogd=self.interfaces[0])
        self.process_ipaddr = self.spb_lan2
        self.process_port = '514'
        self.addIntersegment_DNAT(src_segment=self.vrfs[1], dst_segment=self.vrfs[0], dst_ip=self.remote_tg1_dpip+'/32')
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.vrfs[1],dst_segment=self.vrfs[0], action="allow")
        time.sleep(60)

        self.step.genStep('Verify with syslog collector as remote tg-eth1 ip')
        self.syslog_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.syslog_ip = self.remote_tg1_dpip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.vrfs[1],
                                   dst_segment=self.vrfs[0], action="deny")
        self.deleteIntersegment_DNAT(segment=self.vrfs[1])
        self.updateMGMTServices(self.sp1['name'], syslogd="any")
        self.removeSyslog(self.sp1, self.syslog_ip)