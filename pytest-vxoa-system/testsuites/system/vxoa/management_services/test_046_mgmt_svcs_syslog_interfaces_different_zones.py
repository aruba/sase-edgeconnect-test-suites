import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.test_046_mgmt_svcs_syslog_interfaces_different_zones
]
class TestMgmtSvcsSyslogInterfacesDifferentZone(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57608: Testcase to Verify Syslog with interfaces configured in different zones in default and non-default VRFs.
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

    def test_046_mgmt_svcs_syslog_interfaces_different_zones(self):
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.interfaces[0]], only_vrf_update=True,
                                           vrfs=[self.vrfs[0]], zones=[self.zones[0]])
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.interfaces[0]], only_vrf_update=True,
                                           vrfs=[self.vrfs[0]], zones=[self.zones[1]])
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs[0],
                                   dst_segment=self.vrfs[0], action="allow")

        self.updateMGMTServices(self.sp1['name'], syslogd=self.interfaces[0])
        self.process_ipaddr = self.spb_lan0
        self.process_port = '514'

        self.step.genStep('Verify with syslog collector as tg-eth1')
        self.syslog_hostsess = createSpecificTgInfos([self.drive_data["local_tgs"][0]], 'full')[0]['tgsess']
        self.syslog_ip = self.local_tg1_dpip
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

        self.step.genStep('Verify with syslog collector as remote tg-eth1')
        self.syslog_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.syslog_ip = self.remote_tg1_dpip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))


    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs[0],
                                   dst_segment=self.vrfs[0], action="deny")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.updateMGMTServices(self.sp1['name'], syslogd="any")
        self.removeSyslog(self.sp1, self.syslog_ip)