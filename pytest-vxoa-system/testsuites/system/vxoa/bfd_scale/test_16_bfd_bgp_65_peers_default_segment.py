import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_16_bfd_bgp_65_peers_default_segment
]
class Test16BfdBgp65PeersDefaultSegment(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Total of 65 Peers with BFD; 65 BGP peers on Default segment; 10 routes per peer;
    use default INBOUND & OUTBOUND route-map per peer for BGP.
    Verify the 400 error code. (JIRA for reference VXOA-64775)

    Test steps:
        1. Try to Configure BGP with BFD on ECVB on below sub-interfaces and segments.
           lan0.70 - Default segment - 65 peers
        2. Verify that the Rest API post request throws 400 error code.

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """

    def init(self):
        self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.default_segment_rtr_id,
                                  'peers_cnt': 65,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[6]: 65},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn}
                                 ]

    def systemVxoaBfdBgpOspfNeighborScaleTemp(self):
        is_exception_raised = False
        try:
            self.configBgpOnSp(self.sp_bgp_conf_data)
        except Exception as e:
            if e.code == 400:
                is_exception_raised = True
        self.step.genStep('Verify appliance raises 400 error code if we configure more than 64 BGP peers using Rest API post request.')
        assert_true(is_exception_raised, "Exception not raised even if we config more than 64 BGP peers using Rest APT post request.")

    def test_16_bfd_bgp_65_peers_default_segment(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()

    def tearDown(self):
        try:
            self.removeBgpOnSp(self.sp_bgp_conf_data)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

