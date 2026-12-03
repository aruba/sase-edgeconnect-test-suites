import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_14_bfd_bgp_64_peers_default_segment
]
class Test14BfdBgp64PeersDefaultSegment(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Total of 64 Peers with BFD; 64 BGP peers on Default segment; 10 routes per peer;
    use default INBOUND & OUTBOUND route-map per peer for BGP.

    Test steps:
        1. Initialize Spirent and reserve the ports.
        2. Configure BGP with BFD on Spirent - Configure 64 devices with BGP, 10 routes per device.
        3. Configure BGP with BFD on ECVB on below sub-interfaces and segments.
           lan0.70 - Default segment - 64 peers
        4. Verify BGP peers state on ECVB on all the configured segments.
        5. Verify BGP routes on on ECVB on all the configured segments.
        6. Verify BGP routes re-distribution from ECVB to ECVA1 via SD-WAN fabric on all the configured segments.
        7. Verify 64 bfd sessions are up on ECVB.

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """

    def init(self):
        self.spirent_bgp_conf_prep_data = [{'vlan_id': self.ecvb_lan0_vlan_ids[6], 'no_of_bgp_devices': 64, 'no_of_routes_per_device': self.rts_per_device}]
        self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                  'sp': self.sp_b,
                                  'rtr_id': self.default_segment_rtr_id,
                                  'peers_cnt': 64,
                                  'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[6]: 64},
                                  'sp_asn': self.sp_bgp_asn,
                                  'peer_asn': self.spirent_bgp_asn}
                                 ]

    def after(self):
        self.verify_bfd_session_count(self.sp_b, 64)

    def test_14_bfd_bgp_64_peers_default_segment(self):
        self.systemVxoaBfdBgpOspfNeighborScaleTemp()

