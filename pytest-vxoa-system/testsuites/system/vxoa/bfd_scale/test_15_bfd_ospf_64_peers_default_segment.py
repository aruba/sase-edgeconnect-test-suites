import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_15_bfd_ospf_64_peers_default_segment
]
class Test15BfdOspf64PeersDefaultSegment(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Total of 64 Peers with BFD; 64 OSPF peers on Default segment; 10 routes per peer;
    use default OUTBOUND route-map for OSPF.

    Test steps:
        1. Initialize Spirent and reserve the ports.
        2. Configure OSPF with BFD on Spirent - Configure 64 devices with OSPF, 10 routes per device.
        3. Configure OSPF with BFD on ECVB on below sub-interfaces and segments.
           lan0.10 - Default segment - 64 neighbors
        4. Verify OSPF neighbors state on ECVB on all the configured segments.
        5. Verify OSPF routes on ECVB on all the configured segments.
        6. Verify OSPF routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
        7. Verify 64 bfd sessions are up on ECVB.

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """

    def init(self):
        self.spirent_ospf_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_ospf_devices': 64, 'no_of_routes_per_device': self.rts_per_device}]
        self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.default_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0]),
                                   'neighbors_cnt': 64,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 64}}
                                  ]

    def after(self):
        self.verify_bfd_session_count(self.sp_b, 64)

    def test_15_bfd_ospf_64_peers_default_segment(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()
