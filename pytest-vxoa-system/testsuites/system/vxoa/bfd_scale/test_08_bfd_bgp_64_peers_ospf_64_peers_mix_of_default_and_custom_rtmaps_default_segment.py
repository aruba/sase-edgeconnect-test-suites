import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_08_bfd_bgp_64_peers_ospf_64_peers_mix_of_default_and_custom_rtmaps_default_segment
]
class Test08BfdBgp64PeersOspf64PeersMixOfDefaultAndCustomRtmapsDefaultSegment(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Total of 128 Peers with BFD; 64 BGP & 64 OSPF peers on Default segment; 10 routes per peer;
    use mix of default and custom INBOUND & OUTBOUND route-map per peer for BGP.
    use default OUTBOUND route-map for OSPF.

    Test steps:
        1. Initialize Spirent and reserve the ports.
        2. Configure BGP with BFD on Spirent - Configure 64 devices with BGP, 10 routes per device.
        3. Configure BGP with BFD on ECVB on below sub-interfaces and segments.
           lan0.70 - Default segment - 64 peers
        4. Verify BGP peers state on ECVB on all the configured segments.
        5. Verify BGP routes on on ECVB on all the configured segments.
        6. Verify BGP routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
        7. Configure OSPF with BFD on Spirent - Configure 64 devices with OSPF, 10 routes per device.
        8. Configure OSPF with BFD on ECVB on below sub-interfaces and segments.
           lan0.10 - Default segment - 64 neighbors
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
        self.config_mix_of_default_and_custom_bgp_rtmaps = True

        self.spirent_ospf_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[0], 'no_of_ospf_devices': 64, 'no_of_routes_per_device': self.rts_per_device}]
        self.spirent_bgp_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[6], 'no_of_bgp_devices': 64, 'no_of_routes_per_device': self.rts_per_device}]

        self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                   'sp': self.sp_b,
                                   'rtr_id': self.default_segment_rtr_id,
                                   'area': self.ospf_area,
                                   'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0]),
                                   'neighbors_cnt': 64,
                                   'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 64}}
                                  ]

        self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.default_segment_rtr_id,
                                  'peers_cnt': 64,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[6]: 64},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn}
                                 ]

    def before(self):
        self.createCustomBgpInboundRtmaps(self.sp_b)
        self.createCustomBgpOutboundRtmaps(self.sp_b)

    def after(self):
        self.verify_bfd_session_count(self.sp_b, 128)
        self.deleteCustomBgpInboundRtmaps(self.sp_b, self.custom_bgp_inbound_rtmaps)
        self.deleteCustomBgpOutboundRtmaps(self.sp_b, self.custom_bgp_outbound_rtmaps)

    def test_08_bfd_bgp_64_peers_ospf_64_peers_mix_of_default_and_custom_rtmaps_default_segment(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()

