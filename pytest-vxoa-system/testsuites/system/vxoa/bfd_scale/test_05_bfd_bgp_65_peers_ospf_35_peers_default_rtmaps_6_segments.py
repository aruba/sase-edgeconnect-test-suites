import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_05_bfd_bgp_65_peers_ospf_35_peers_default_rtmaps_6_segments,
    pytest.mark.skip()
]
class Test05BfdBgp65PeersOspf35PeersDefaultRtmaps6Segments(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Note: This testcase is invalid as we get 400 error code if we try to configure more than 64 BGP peers using Rest API. So disabled it.
    JIRA for reference: VXOA-64775
    Initially it was written by assuming if we try to configure more than 64 BGP peers, BGP will establish with 64 peers and other peers will be ignored.
    Separate Negative testcase "test_16_bgp_65_peers_default_segment" is added to verify 400 error code if we try to configure more than 64 BGP peers using Rest API.

    Total of 100 Peers with BFD; 65 BGP & 35 OSPF peers; 10 routes per peer;
    use default INBOUND & OUTBOUND route-map per peer & total of 6 segments
    Only 64 BGP peers should come-up with 'Established' state as the maximum supported BGP neighbors are 64.

    Test steps:
        1. Initialize Spirent and reserve the ports.
        2. Configure BGP with BFD on Spirent - Configure 65 devices with BGP, 10 routes per device.
        3. Configure BGP with BFD on ECVB on below sub-interfaces and segments.
           lan0.40 - Yellow segment - 20 peers
           lan0.50 - Orange segment - 20 peers
           lan0.60 - Black segment  - 25 peers
           Total 65 BGP peer
        4. Verify BGP peers state on ECVB on all the configured segments.
        5. Verify BGP routes on on ECVB on all the configured segments.
        6. Verify BGP routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
        7. Configure OSPF with BFD on Spirent - Configure 35 devices with OSPF, 10 routes per device.
        8. Configure OSPF with BFD on ECVB on below sub-interfaces and segments.
           lan0.10 - Default segment - 10 neighbors
           lan0.20 - Red segment - 10 neighbors
           lan0.30 - Green segment - 15 neighbors
           Total 35 OSPF neighbors
        9. Verify OSPF neighbors state on ECVB on all the configured segments.
       10. Verify OSPF routes on ECVB on all the configured segments.
       11. Verify OSPF routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
       12. Verify 99 bfd sessions are up on ECVB.

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """

    def init(self):
        self.spirent_ospf_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_ospf_devices': 10, 'no_of_routes_per_device': self.rts_per_device},
                                            {'vlan_id': self.ecvb_lan0_vlan_ids[1], 'no_of_ospf_devices': 10, 'no_of_routes_per_device': self.rts_per_device},
                                            {'vlan_id': self.ecvb_lan0_vlan_ids[2], 'no_of_ospf_devices': 15, 'no_of_routes_per_device': self.rts_per_device}]

        self.spirent_bgp_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[3], 'no_of_bgp_devices': 20, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[4], 'no_of_bgp_devices': 20, 'no_of_routes_per_device': self.rts_per_device},
                                           {'vlan_id': self.ecvb_lan0_vlan_ids[5], 'no_of_bgp_devices': 25, 'no_of_routes_per_device': self.rts_per_device}]

        self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.default_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0]),
                                   'neighbors_cnt': 10,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 10}},
                                  {'segment': self.red_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.red_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[1]),
                                   'neighbors_cnt': 10,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[1]: 10}},
                                  {'segment': self.green_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.green_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[2]),
                                   'neighbors_cnt': 15,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[2]: 15}}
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
                                  'peers_cnt': 25,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[5]: 25},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn}
                                 ]

    def after(self):
        self.verify_bfd_session_count(self.sp_b, 99)

    def test_05_bfd_bgp_65_peers_ospf_35_peers_default_rtmaps_6_segments(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()

