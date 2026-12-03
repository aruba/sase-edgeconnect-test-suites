import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_52_TE_1185_bgp_ipv6_rt_map_prefix_exceeds_128_chars
]
class test_52_TE_1185_bgp_ipv6_rt_map_prefix_exceeds_128_chars(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify outbound route map with 20 Prefixes.

    author: sselvarajan
    Category/group:Routing
    Feature:BGP-IPv6
    CFD: VXOA-57839(IPv6 coverage) ,TE-1185
    Supported version: 9.3.0

    Test Steps:
        1)Enable eBGP bw the appliance ecvb(asn 200),vr5(asn 100) and vr4(asn 300)  Using systemVxoaBgpIPv6().
        2)Configure static routes -30 NOs in VR4.
        3)Verify all the 30-Nos prefixes present in sh rtm rib output on appliance.
        4)Verify all the 30-Nos prefixes are advertised to VR5 in the appliance ecvb.
        5)Verify all the 30-Nos prefixes are present in VR5.
        6)Create outbound route-map matching source protocol as bgp,prefixes only 20 prefixes.
        7)Verify the 30 prefixes are present in rtm and 20 prefixes are adevertised in appliance ecvb.
        8)Verify 20 prefixes are present in VR5.
        9)Clear the BGP from the VR5
        10)Repeat the verification steps 7 & 8.

    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan2 and VR5 g1, ecvb lan1 VR4 g1 default segment

    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][4], self.drive_data['vrs'][3]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.sp_id = self.sps.index(self.sp)
        self.segment = self.default_segment
        self.sp_asn = 200
        self.peer_ip = self.drive_data['vr5_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'lan2'
        self.peer_asn = 100
        self.peer_keep_alive_timer = 30
        self.peer_hold_timer = 90
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr5_g1_ipv6'][0].split("/")[0],
                                 self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr5_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
        self.vr_asn = 100
        self.vr_remote_as = 200
        self.exp_vr_bgp_rts = self.ecva_default_seg_ipv6_static_rts
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.vr_comm = "191:91"
        self.bgp_comm = "200:200,301:201,401:202"
        self.bgp_med = "70"
        self.non_def_rtmap_outbound = "test_outbound_rtmap_tc43"
        self.peer_ip2 = self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]
        self.peer_local_interface2 = 'lan1.10'
        self.peer_asn2 = 300
        self.bgp_vr2 = self.vrs[1]
        self.vr2_bgp_neighbor = self.drive_data['ecvb_lan1.10_ipv6'][0].split("/")[0]
        self.vr_bgp_conf = ["route-map map1 permit 10", "set community {}".format(self.vr_comm), "exit",
                            "router bgp {}".format(str(self.peer_asn2)), "address-family ipv6",
                            "neighbor {} route-map map1 out".format(self.vr2_bgp_neighbor),
                            "neighbor {} send-community".format(self.vr2_bgp_neighbor), "exit", "exit", "exit"]
        self.del_vr_bgp_conf = ["no route-map map1 permit 10", "exit"]
        self.add_vr4_ipv6_static_rt = "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128," \
                                      "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128," \
                                      "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128," \
                                      (lab_credentials.get('ip6_0767') + "/128," + lab_credentials.get('ip6_0768') + "/128")
        self.exp_prefixes = self.vr4_ipv6_static_rts + self.add_vr4_ipv6_static_rt.split(',')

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
                               vr_asn=self.peer_asn2, remote_as=self.sp_asn,
                               redistribute=self.vr_redistribute, password=self.vr_md5_pwd)

    def test_52_TE_1185_bgp_ipv6_rt_map_prefix_exceeds_128_chars(self):
        self.confIPv6StaticRtsInVr(self.bgp_vr2, [{'route': x, 'nh': 'Null0'} for x in self.add_vr4_ipv6_static_rt.split(',')])
        self.systemVxoaBgpIPv6()
        time.sleep(5)
        self.step.genStep("Verify routes present in sh rtm rib output")
        self.verify_rtm_rib(self.ecvb_session, self.exp_prefixes, nexthop=self.peer_ip2)
        self.verify_route_adverised_to_neighbor(self.ecvb_session, self.exp_sp_bgp_peers[0], self.exp_prefixes)
        self.step.genStep("Verify matching local BGP routes prefixes {} redistributed to BGP peer "
                          "VR {} ".format(self.exp_prefixes, self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False)
        self.step.genStep("Create outbound route-map matching local BGP routes with matching 20 prefixes and permit")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", prefix="|".join(self.exp_prefixes[:20]))
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.non_def_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)

        time.sleep(10)
        self.verify_rtm_rib(self.ecvb_session, self.exp_prefixes, nexthop=self.peer_ip2)
        self.verify_route_adverised_to_neighbor(self.ecvb_session, self.exp_sp_bgp_peers[0], self.exp_prefixes[:20])
        self.step.genStep("Verify matching local BGP routes prefixes {} redistributed to BGP peer "
                          "VR {} ".format(self.exp_prefixes[:20], self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes[:20], full_details=False)
        self.step.genStep(
            "Clear BGP neighbors in {} and then verify neighbor status is up.".format(self.bgp_vr['name']))
        self.bgp_vr['vr_sess'].execute("clear bgp * all %s" % str(self.sp_asn))
        assert_true(self.isBgpPeersStateEstablished(self.sp, self.exp_sp_bgp_peers, self.default_segment))
        self.verify_rtm_rib(self.ecvb_session, self.exp_prefixes, nexthop=self.peer_ip2)
        self.verify_route_adverised_to_neighbor(self.ecvb_session, self.exp_sp_bgp_peers[0], self.exp_prefixes[:20])
        self.step.genStep("Verify matching local BGP routes prefixes {} redistributed to BGP peer "
                          "VR {} ".format(self.exp_prefixes[:20], self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes[:20], full_details=False)

    def tearDown(self):
        try:
            self.ConfigVR(self.del_vr_bgp_conf, VR=self.bgp_vr2)
            self.confIPv6StaticRtsInVr(self.bgp_vr2,
                                       [{'route': x, 'nh': 'Null0'} for x in self.add_vr4_ipv6_static_rt.split(',')],
                                       remove=True)
            self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
