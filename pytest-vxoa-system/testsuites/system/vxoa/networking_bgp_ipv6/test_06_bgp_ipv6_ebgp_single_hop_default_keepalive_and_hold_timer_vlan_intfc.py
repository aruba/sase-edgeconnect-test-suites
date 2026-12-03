import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_06_bgp_ipv6_ebgp_single_hop_default_keepalive_and_hold_timer_vlan_intfc
]
class Test06BgpIPv6EBgpSingleHopDefaultKeepaliveAndHoldTimerVlanIntfc(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP over Single hop Peer Adjacency [EBGP] with default Keepalive and Hold Timer on vlan interface

    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan1.10 and VR4 g1.10, default segment

    Category/group: Routing
    Feature: BGP IPv6
    author: npadala
    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][3]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.segment = self.default_segment
        self.sp_asn = 200
        self.graceful_restart = True
        self.as_path_propagate = True
        self.peer_ip = self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'lan1.10'
        self.peer_asn = 100
        self.peer_keep_alive_timer = 30
        self.peer_hold_timer = 90
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr4_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecvb_lan1.10_ipv6'][0].split("/")[0]
        self.vr_asn = 100
        self.vr_remote_as = 200
        self.exp_vr_bgp_rts = self.ecvb_default_seg_ipv6_static_rts

    def test_06_bgp_ipv6_ebgp_single_hop_default_keepalive_and_hold_timer_vlan_intfc(self):
        self.systemVxoaBgpIPv6()

