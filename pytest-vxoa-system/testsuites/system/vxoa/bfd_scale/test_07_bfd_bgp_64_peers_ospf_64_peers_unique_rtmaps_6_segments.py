import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_07_bfd_bgp_64_peers_ospf_64_peers_unique_rtmaps_6_segments
]
class Test07BfdBgp64PeersOspf64PeersUniqueRtmaps6Segments(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Total of 128 Peers with BFD; 64 BGP & 64 OSPF peers; 10 routes per peer;
    use custom INBOUND & OUTBOUND route-map per peer for BGP.
    use custom OUTBOUND route-map for OSPF.
    Total of 6 segments

    Test steps:
        1. Initialize Spirent and reserve the ports.
        2. Configure BGP with BFD on Spirent - Configure 64 devices with BGP, 10 routes per device.
        3. Configure BGP with BFD on ECVB on below sub-interfaces and segments.
           lan0.40 - Yellow segment - 20 peers
           lan0.50 - Orange segment - 20 peers
           lan0.60 - Black segment  - 24 peers
           Total 64 BGP peer
        4. Verify BGP peers state on ECVB on all the configured segments.
        5. Verify BGP routes on on ECVB on all the configured segments.
        6. Verify BGP routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
        7. Configure OSPF with BFD on Spirent - Configure 64 devices with OSPF, 10 routes per device.
        8. Configure OSPF with BFD on ECVB on below sub-interfaces and segments.
           lan0.10 - Default segment - 20 neighbors
           lan0.20 - Red segment - 20 neighbors
           lan0.30 - Green segment - 24 neighbors
           Total 64 OSPF neighbors
        9. Verify OSPF neighbors state on ECVB on all the configured segments.
       10. Verify OSPF routes on ECVB on all the configured segments.
       11. Verify OSPF routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
       12. Verify 128 bfd sessions are up on ECVB.

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """

    def init(self):
        self.config_custom_bgp_rtmaps = True
        self.config_custom_ospf_rtmaps = True
        self.spirent_ospf_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_ospf_devices': 20, 'no_of_routes_per_device': self.rts_per_device},
                                            {'vlan_id': self.ecvb_lan0_vlan_ids[1], 'no_of_ospf_devices': 20, 'no_of_routes_per_device': self.rts_per_device},
                                            {'vlan_id': self.ecvb_lan0_vlan_ids[2], 'no_of_ospf_devices': 24, 'no_of_routes_per_device': self.rts_per_device}]

        self.spirent_bgp_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[3], 'no_of_bgp_devices': 20, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[4], 'no_of_bgp_devices': 20, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[5], 'no_of_bgp_devices': 24, 'no_of_routes_per_device': self.rts_per_device}]

        self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.default_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0]),
                                   'neighbors_cnt': 20,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 20}},
                                  {'segment': self.red_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.red_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[1]),
                                   'neighbors_cnt': 20,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[1]: 20}},
                                  {'segment': self.green_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.green_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[2]),
                                   'neighbors_cnt': 24,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[2]: 24}}
                                  ]

        self.sp_bgp_conf_data = [{'segment': self.yellow_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.yellow_segment_rtr_id,
                                  'peers_cnt': 20,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[3]: 20},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn},
                                 {'segment': self.orange_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.orange_segment_rtr_id,
                                  'peers_cnt': 20,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[4]: 20},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn},
                                 {'segment': self.black_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.black_segment_rtr_id,
                                  'peers_cnt': 24,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[5]: 24},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn}
                                 ]

    def before(self):
        self.createCustomBgpInboundRtmaps(self.sp_b)
        self.createCustomBgpOutboundRtmaps(self.sp_b)
        self.createCustomOspfOutboundRtmaps(self.sp_b)

    def after(self):
        self.verify_bfd_session_count(self.sp_b, 128)
        self.deleteCustomBgpInboundRtmaps(self.sp_b, self.custom_bgp_inbound_rtmaps)
        self.deleteCustomBgpOutboundRtmaps(self.sp_b, self.custom_bgp_outbound_rtmaps)
        self.deleteCustomOspfOutboundRtmaps(self.sp_b, self.custom_ospf_outbound_rtmaps)

    def test_07_bfd_bgp_64_peers_ospf_64_peers_unique_rtmaps_6_segments(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()

