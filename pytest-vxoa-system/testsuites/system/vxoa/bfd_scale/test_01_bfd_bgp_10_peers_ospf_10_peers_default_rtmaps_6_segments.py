import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_01_bfd_bgp_10_peers_ospf_10_peers_default_rtmaps_6_segments
]
class Test01BfdBgp10PeersOspf10PeersDefaultRtmaps6Segments(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Total of 20 Peers with BFD; 10 BGP & 10 OSPF peers; 10 routes per peer;
    use default INBOUND & OUTBOUND route-map per peer & total of 6 segments

    Test steps:
        1. Initialize Spirent and reserve the ports.
        2. Configure BGP with BFD on Spirent - Configure 10 devices with BGP, 10 routes per device.
        3. Configure BGP with BFD on ECVB on below sub-interfaces and segments.
           lan0.10 - Default segment
           lan0.20 - Red segment
           lan0.30 - Green segment
           lan0.40 - Yellow segment
           lan0.50 - Orange segment
           Configure total 10 BGP peer - 5 segments * 2 peers per segment.
        4. Verify BGP peers state on ECVB on all the configured segments.
        5. Verify BGP routes on on ECVB on all the configured segments.
        6. Verify BGP routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
        7. Configure OSPF with BFD on Spirent - Configure 10 devices with OSPF, 10 routes per device.
        8. Configure OSPF with BFD on ECVB on the sub-interfaces lan0.60 and black segment.
           Configure 10 neighbors
        9. Verify OSPF neighbors state on ECVB Black segment.
       10. Verify OSPF routes on ECVB Black segment.
       11. Verify OSPF routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on Black segment.
       12. Verify 20 bfd sessions are up on ECVB.

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """

    def init(self):
        self.spirent_bgp_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_bgp_devices': 2, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[1], 'no_of_bgp_devices': 2, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[2], 'no_of_bgp_devices': 2, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[3], 'no_of_bgp_devices': 2, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[4], 'no_of_bgp_devices': 2, 'no_of_routes_per_device': self.rts_per_device}]

        self.spirent_ospf_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[5], 'no_of_ospf_devices': 10, 'no_of_routes_per_device': self.rts_per_device}]

        self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.default_segment_rtr_id,
                                  'peers_cnt': 2,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 2},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn},
                                 {'segment': self.red_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.red_segment_rtr_id,
                                  'peers_cnt': 2,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[1]: 2},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn},
                                 {'segment': self.green_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.green_segment_rtr_id,
                                  'peers_cnt': 2,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[2]: 2},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn},
                                 {'segment': self.yellow_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.yellow_segment_rtr_id,
                                  'peers_cnt': 2,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[3]: 2},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn},
                                 {'segment': self.orange_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.orange_segment_rtr_id,
                                  'peers_cnt': 2,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[4]: 2},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn}
                                 ]
        self.sp_ospf_conf_data = [{'segment': self.black_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.black_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[5]),
                                   'neighbors_cnt': 10,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[5]: 10}}]

    def after(self):
        self.verify_bfd_session_count(self.sp_b, 20)

    def test_01_bfd_bgp_10_peers_ospf_10_peers_default_rtmaps_6_segments(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()
