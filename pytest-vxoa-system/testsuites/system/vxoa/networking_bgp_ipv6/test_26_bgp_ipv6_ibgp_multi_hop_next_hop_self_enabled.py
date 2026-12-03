import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_26_bgp_ipv6_ibgp_multi_hop_next_hop_self_enabled
]
class test_26_bgp_ipv6_ibgp_multi_hop_next_hop_self_enabled(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP over Multi hop Peer Adjacency [IBGP] with next-hop self enabled.

    Test bed: SQA_Auto_VRF6
    iBGP session between ECVB lan2 and VR6 g1(multi hop), default segment
    eBGP session between ECVB lan1 and VR4 G1, default segment
    Steps:
        1)Configure iBGP between the appliance ecvb and VR6 with ASN 100 with next-hop self enabled and multi-hop.
        2)Configure eBGP between the appliance ecvb(ASN 100) and VR4(ASN 200).
        3)Above steps(1&2) are using systemVxoaBgpIPv6() and verify the BGP routes in appliance,VR and SDWAN routes on
            the appliances.
        4)Verify the eBGP routes received from the VR4 neighbor are redistributed to the iBGP peer VR5 with
            next-hop value as ecvb lan2 IPv6 address.

    Category/group: Routing
    Feature: BGP IPv6
    author: sselvarajan
    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][5], self.drive_data['vrs'][3], self.drive_data['vrs'][4]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.segment = self.default_segment
        self.peer_next_hop_self = True
        self.peer_directly_connected = False
        self.sp_asn = 100
        self.peer_ip = self.drive_data['vr6_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'lan2'
        self.peer_asn = 100
        self.peer_keep_alive_timer = 30
        self.peer_hold_timer = 90
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr6_g1_ipv6'][0].split("/")[0],
                                 self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr6_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
        self.vr_asn = 100
        self.vr_remote_as = 100
        self.exp_vr_bgp_rts = self.ecvb_default_seg_ipv6_static_rts

        self.peer_ip2 = self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]
        self.peer_local_interface2 = 'lan1.10'
        self.peer_asn2 = 200
        self.bgp_vr2 = self.vrs[1]
        self.vr2_bgp_neighbor = self.drive_data['ecvb_lan1.10_ipv6'][0].split("/")[0]
        self.exp_prefixes = self.vr4_ipv6_static_rts

    def addAdditionalBgpPeersOnSp(self):
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip2,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface2,
                            peer_asn=self.peer_asn2, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=False, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.peer_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)

    def addAdditionalBgpConfOnVr(self):
        self.configIPv6BgpOnVR(self.bgp_vr2, self.vr2_bgp_neighbor, multi_hop=self.multi_hop,
                               max_hop_cnt=self.max_hop_cnt,
                               vr_asn=self.peer_asn2, remote_as=self.vr_asn,
                               redistribute=self.vr_redistribute, password=self.vr_md5_pwd)

    def test_26_bgp_ipv6_ibgp_multi_hop_next_hop_self_enabled(self):
        self.confIPv6Intfcs(self.vrs[2], 'g2', self.drive_data['vr5_g2_ipv6'][0])
        self.step.genStep("Add static route '%s' on %s %s segment to reach %s for BGP over multi-hop" %
                          ((self.drive_data['vr6_g1_ipv6'][0].split("::")[0] + '::/64'), self.ecvb['name'],
                           self.default_segment, self.vrs[0]['name']))
        self.addIPv6StaticRoutesOnSp(self.sp, segment="Default",
                                     prefixes=[self.drive_data['vr6_g1_ipv6'][0].split("::")[0] + '::/64'],
                                     nexthop=self.drive_data['vr5_g1_ipv6'][0].split("/")[0])
        self.step.genStep("Add static route '%s' on %s to reach %s for BGP over multi hop" %
                          (self.drive_data['ecvb_lan2_ipv6'][0].split("::")[0] + '::/64', self.vrs[0]['name'],
                           self.ecvb['name']))
        self.confIPv6StaticRtsInVr(self.vrs[0],
                                   [{'route': self.drive_data['ecvb_lan2_ipv6'][0].split("::")[0] + '::/64',
                                     'nh': self.drive_data['vr5_g2_ipv6'][0].split("/")[0]}])

        self.systemVxoaBgpIPv6()
        self.step.genStep("Verify the routes from {} present in {} with next hop as "
                          "{}".format(self.vr_names[1], self.vr_names[0], self.vr_bgp_neighbor))
        self.VerifyVrBgpNexthop(self.bgp_vr, self.exp_prefixes, self.vr_bgp_neighbor)
        self.step.genStep("Remove the static routes in the appliance {} and {}".format(self.sp['name'],
                                                                                       self.vrs[0]['name']))
        self.remove_static_routes()

    def remove_static_routes(self):
        self.confIPv6Intfcs(self.vrs[2], 'g2', self.drive_data['vr5_g2_ipv6'][0], remove=True)
        self.removeStaticRoutesOnSp(self.sp, segment="Default",
                                    prefixes=[self.drive_data['vr6_g1_ipv6'][0].split("::")[0] + '::/64'])
        self.confIPv6StaticRtsInVr(self.vrs[0], [{'route': self.drive_data['ecvb_lan2_ipv6'][0].split("::")[0] + '::/64',
                                                  'nh': self.drive_data['vr5_g2_ipv6'][0].split("/")[0]}],
                                                  remove=True)
