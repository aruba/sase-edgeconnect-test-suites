import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_20_bgp_ipv6_ibgp_single_hop_peer_type_pe_router
]
class Test20BgpIPv6IBgpSingleHopPeerTypePeRouter(SystemVxoaBgpIPv6, TestCase):
    """
    Verify  if no BGP routes  advertised to SD-WAN Fabric when Peer type is set to PE-router

    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan2 and VR5 g1, default segment

    Category/group: Routing
    Feature: BGP IPv6
    author: npadala
    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][4]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.segment = self.default_segment
        self.sp_asn = 100
        self.peer_ip = self.drive_data['vr5_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'lan2'
        self.peer_asn = 100
        self.peer_type = 'PE-router'
        self.peer_keep_alive_timer = 30
        self.peer_hold_timer = 90
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr5_g1_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.vr5_ipv6_static_rts
        self.exp_sp_sdwan_bgp_rts = []
        self.non_exp_sp_sdwan_bgp_rts = self.vr5_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
        self.vr_asn = 100
        self.vr_remote_as = 100
        self.exp_vr_bgp_rts = self.ecvb_default_seg_ipv6_static_rts

    def verifySpSdwanBgpRoutes(self, sp, received_from_sp, exp_routes, segment='Default', full_details=False):
        self.step.genStep('Verify  if no BGP routes  advertised to SD-WAN Fabric when Peer type is set to PE-router')
        act_routes = self.getSpSdwanRoutes(sp, received_from_sp, segment, full_details)
        self.step.genInfo('Expected BGP SD-wan routes on the appliance "%s" are: %s' % (sp['name'], exp_routes))
        assert_true(all(map(lambda x: True if x not in act_routes else False, self.non_exp_sp_sdwan_bgp_rts)), 'Non Expected BGP Sdwan routes are preset on the appliance %s.' % sp['name'])

    def test_20_bgp_ipv6_ibgp_single_hop_peer_type_pe_router(self):
        self.systemVxoaBgpIPv6()

