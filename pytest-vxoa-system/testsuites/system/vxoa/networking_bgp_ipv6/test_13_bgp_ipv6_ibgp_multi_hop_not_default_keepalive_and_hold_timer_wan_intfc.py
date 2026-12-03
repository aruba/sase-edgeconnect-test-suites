import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_13_bgp_ipv6_ibgp_multi_hop_not_default_keepalive_and_hold_timer_wan_intfc
]
class Test13BgpIPv6IBgpMultiHopNonDefaultKeepaliveAndHoldTimerWanIntfc(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP over multi hop Peer Adjacency [IBGP] with non default Keepalive and Hold Timer on wan interface

    Test bed: SQA_Auto_VRF6
    BGP session between ECVA wan2 and VR3 g1, default segment

    Category/group: Routing
    Feature: BGP IPv6
    author: npadala
    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][2]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecva
        self.segment = self.default_segment
        self.sp_asn = 100
        self.peer_ip = self.drive_data['vr3_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'wan2'
        self.peer_asn = 100
        self.peer_directly_connected = False    # Multi hop
        self.peer_keep_alive_timer = 60
        self.peer_hold_timer = 180
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr3_g1_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr3_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecva_wan2_ipv6'][0].split("/")[0]
        self.vr_asn = 100
        self.vr_remote_as = 100
        self.multi_hop = True
        self.max_hop_cnt = 2
        self.exp_vr_bgp_rts = self.ecvb_default_seg_ipv6_static_rts
        self.sp = self.sdwan_src_sp = self.ecva
        self.sdwan_dst_sp = self.ecvb

    def test_13_bgp_ipv6_ibgp_multi_hop_not_default_keepalive_and_hold_timer_wan_intfc(self):
        self.systemVxoaBgpIPv6()
