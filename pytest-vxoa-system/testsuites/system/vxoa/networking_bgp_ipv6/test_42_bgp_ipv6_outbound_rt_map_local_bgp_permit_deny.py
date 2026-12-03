import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_42_bgp_ipv6_outbound_rt_map_local_bgp_permit_deny
]
class test_42_bgp_ipv6_outbound_rt_map_local_bgp_permit_deny(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify outbound route map matching local learned BGP routes.


     Steps:
        1)Enable eBGP bw the appliance ecvb(asn 200),vr5(asn 100) and vr4(asn 300)  Using systemVxoaBgpIPv6().
        2)Create outbound route-map matching source protocol as bgp and set action as "permit".
        3)Verify the bgp prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are present in VR5.
        4)Create outbound route-map matching source protocol as bgp and set action as "deny".
        5)Verify the bgp prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are not present in VR5.
        6)Create outbound route-map matching source protocol as bgp and set MED value as 30.
        4)Verify the bgp prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" has MED value "30" in VR5.
        5)Create outbound route-map matching source protocol as bgp and set nhop value as "<redacted-ip>".
        6)Verify the bgp prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" has nhop value "<redacted-ip>" in VR5.
        7)Create outbound route-map matching source protocol as bgp and set community value as "19:91".
        8)Verify the bgp prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" has community value "19:91" in VR5.
        9)Create outbound route-map matching source protocol as bgp and set as_prepend count 10.
        10)Verify the bgp prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" has as_path as "200 200 200 200 200 200 200 200 200 200
          200 300" in VR5.


    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan2 and VR5 g1, default segment

    Category/group: Routing
    Feature: BGP IPv6
    author: sselvarajan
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
        self.exp_prefixes = self.vr4_ipv6_static_rts
        self.bgp_comm = "19:91"
        self.bgp_med = "30"
        self.non_def_rtmap_outbound = "test_outbound_rtmap_tc42"
        self.bgp_nhop, self.new_bgp_nhop = (lab_credentials.get('ip6_0791')), (lab_credentials.get('ip6_0793'))

        self.peer_ip2 = self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]
        self.peer_local_interface2 = 'lan1.10'
        self.peer_asn2 = 300
        self.bgp_vr2 = self.vrs[1]
        self.vr2_bgp_neighbor = self.drive_data['ecvb_lan1.10_ipv6'][0].split("/")[0]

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

    def test_42_bgp_ipv6_outbound_rt_map_local_bgp_permit_deny(self):
        self.systemVxoaBgpIPv6()
        self.step.genStep("Create outbound route-map matching local BGP routes and permit")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp")
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.non_def_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)

        time.sleep(20)
        self.step.genStep("Verify matching local BGP routes {} redistributed to BGP peer "
                          "VR {} ".format(self.exp_prefixes, self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False)
        self.step.genStep("Configure outbound route-map matching local BGP with deny and verify routes {} are not"
                          "redistributed to the peer {}".format(self.exp_prefixes, self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", action="deny")
        time.sleep(20)
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False, negative=True)
        self.step.genStep("Create outbound route-map matching local BGP routes {}"
                          "with set MED {}".format(self.exp_prefixes, self.bgp_med))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", bgp_med=self.bgp_med)
        time.sleep(20)
        self.step.genStep("Verify matching local BGP routes {}  redistributed to "
                          "VR {} with med {}".format(self.exp_prefixes, self.bgp_vr['name'], self.bgp_med))
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_prefixes],
                                                metric=self.bgp_med, admin_distance="20", vr=True)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True) #removed connected
        self.step.genStep("Create outbound route-map matching local BGP routes {} and "
                          "set next-hop value as {} ".format(self.exp_prefixes, self.bgp_nhop))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", next_hop=self.bgp_nhop)
        time.sleep(20)
        self.VerifyVrBgpNexthop(self.bgp_vr, self.exp_prefixes, self.bgp_nhop)
        self.step.genStep("Create outbound route-map matching local BGP routes {} and "
                          "set community value as {} ".format(self.exp_prefixes, self.bgp_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", bgp_community=self.bgp_comm)
        time.sleep(20)
        self.VerifyVrBgpCommunity(self.bgp_vr, self.exp_prefixes, self.bgp_comm)
        self.step.genStep("Create outbound route-map matching local BGP routes {} and "
                          "set as-prepend count value as {} ".format(self.exp_prefixes, "10"))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", as_prepend="10")
        self.step.genStep("Verify as_prepend in the peer")
        self.VerifyVrBgpAsPath(self.bgp_vr, self.exp_prefixes, 10, str(self.sp_asn), src_asn=str(self.peer_asn2))

    def tearDown(self):
        try:
            self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
