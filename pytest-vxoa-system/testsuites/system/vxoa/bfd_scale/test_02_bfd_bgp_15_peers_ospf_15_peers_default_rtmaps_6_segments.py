import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_02_bfd_bgp_15_peers_ospf_15_peers_default_rtmaps_6_segments
]
class Test02BfdBgp15PeersOspf15PeersDefaultRtmaps6Segments(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Total of 30 Peers with BFD; 15 BGP & 15 OSPF peers; 10 routes per peer;
    use default INBOUND & OUTBOUND route-map per peer & total of 6 segments

    Test steps:
        1. Initialize Spirent and reserve the ports.
        2. Configure BGP with BFD on Spirent - Configure 15 devices with BGP, 10 routes per device.
        3. Configure BGP with BFD on ECVB on below sub-interfaces and segments.
           lan0.40 - Yellow segment
           lan0.50 - Orange segment
           lan0.60 - Black segment
           Configure total 15 BGP peer - 3 segments * 5 peers per segment.
        4. Verify BGP peers state on ECVB on all the configured segments.
        5. Verify BGP routes on on ECVB on all the configured segments.
        6. Verify BGP routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
        7. Configure OSPF with BFD on Spirent - Configure 15 devices with OSPF, 10 routes per device.
        8. Configure OSPF with BFD on ECVB on below sub-interfaces and segments.
           lan0.10 - Default segment
           lan0.20 - Red segment
           lan0.30 - Green segment
           Configure total 15 OSPF neighbors - 3 segments * 5 neighbors per segment.
        9. Verify OSPF neighbors state on ECVB on all the configured segments.
       10. Verify OSPF routes on ECVB on all the configured segments.
       11. Verify OSPF routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
       12. Verify 30 bfd sessions are up on ECVB.

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """

    def init(self):
        self.spirent_ospf_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_ospf_devices': 5, 'no_of_routes_per_device': self.rts_per_device},
                                            {'vlan_id': self.ecvb_lan0_vlan_ids[1], 'no_of_ospf_devices': 5, 'no_of_routes_per_device': self.rts_per_device},
                                            {'vlan_id': self.ecvb_lan0_vlan_ids[2], 'no_of_ospf_devices': 5, 'no_of_routes_per_device': self.rts_per_device}]

        self.spirent_bgp_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[3], 'no_of_bgp_devices': 5, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[4], 'no_of_bgp_devices': 5, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[5], 'no_of_bgp_devices': 5, 'no_of_routes_per_device': self.rts_per_device}]

        self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.default_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0]),
                                   'neighbors_cnt': 5,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 5}},
                                  {'segment': self.red_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.red_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[1]),
                                   'neighbors_cnt': 5,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[1]: 5}},
                                  {'segment': self.green_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.green_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[2]),
                                   'neighbors_cnt': 5,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[2]: 5}}
                                  ]

        self.sp_bgp_conf_data = [{'segment': self.yellow_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.yellow_segment_rtr_id,
                                  'peers_cnt': 5,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[3]: 5},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn},
                                 {'segment': self.orange_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.orange_segment_rtr_id,
                                  'peers_cnt': 5,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[4]: 5},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn},
                                 {'segment': self.black_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.black_segment_rtr_id,
                                  'peers_cnt': 5,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[5]: 5},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn}
                                 ]

    def after(self):
        self.verify_bfd_session_count(self.sp_b, 30)

    def test_02_bfd_bgp_15_peers_ospf_15_peers_default_rtmaps_6_segments(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()

