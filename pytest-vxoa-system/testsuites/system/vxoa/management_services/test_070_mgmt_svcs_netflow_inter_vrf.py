import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.test_070_mgmt_svcs_netflow_inter_vrf
]
class TestMgmtSvcsNetflowInterVRF(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57621: Testcase to Verify Netflow and IPFIX with inter VRF configuration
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

    def test_070_mgmt_svcs_netflow_inter_vrf(self):
        # configure netflow collector
        # start netflow capture on collector
        # start traffic on TGs
        # verify netflow dump on tg

        self.updateMGMTServices(self.sp1['name'], netflowd=self.interfaces[0])
        self.process_ipaddr = self.spb_lan2

        self.addIntersegment_DNAT(src_segment=self.vrfs[1], dst_segment=self.vrfs[0],
                                  dst_ip=self.remote_tg1_dpip + '/32')
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.vrfs[1],
                                   dst_segment=self.vrfs[0], action="allow")
        time.sleep(60)

        self.step.genStep('Verify with netflow collector at remote tg-eth1')
        nfcollector_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.nfcollector_ip = self.remote_tg1_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.vrfs[1],
                                   dst_segment=self.vrfs[0], action="deny")
        self.deleteIntersegment_DNAT(segment=self.vrfs[1])
        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.removeNetflowCollector(self.sp1)