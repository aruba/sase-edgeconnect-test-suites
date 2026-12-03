import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_37_bgp_ipv6_outbound_rt_map_fabric_prefixes_set_attributes
]
class test_37_bgp_ipv6_outbound_rt_map_fabric_prefixes_set_attributes(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify outbound route map matching sdwan-fabric prefixes and set attributes.

    Steps:
        1)Enable eBGP bw the appliance ecvb(asn 100) and vr5(asn 200) Using systemVxoaBgpIPv6().
        2)Create outbound route-map matching "SDWAN-FABRIC" and prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128" and set MED "55".
        3)Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" MED
         value in the VR5 should be 55.
        4)Modify the MED value to "60" in the route-map and Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" MED
         value in the VR5 should be 60.
        5)Create outbound route-map matching "SDWAN-FABRIC" and prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128" and set community "100:200,101:201,101:202".
        6)Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" community
         value in the VR5 should be "100:200,101:201,101:202".
        7)Modify the community value to "100:200,101:201,101:202,101:203,101:204,101:205" in the route-map and
          Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" value in the VR5 should be
          "100:200,101:201,101:202,101:203,101:204,101:205"
        8)Create outbound route-map matching "SDWAN-FABRIC" and prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128" and set nhop "<redacted-ip>".
        9)Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" nhop
         value in the VR5 should be "<redacted-ip>".
        10)Modify the nhop value to "<redacted-ip>" in the route-map and Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,
         <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" nhop value in the VR5 should be "<redacted-ip>".
        11)Enable next-hop-self under BGP peer config on the appliance ecvb and verify the prefixes
         "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" still has the next-hop value "<redacted-ip>" in VR5.
    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan2 and VR5 g1, default segment

    Category/group: Routing
    Feature: BGP IPv6
    author: sselvarajan
    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][4]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.sp_id = self.sps.index(self.sp)
        self.segment = self.default_segment
        self.sp_asn = 100
        self.peer_ip = self.drive_data['vr5_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'lan2'
        self.peer_asn = 200
        self.peer_keep_alive_timer = 30
        self.peer_hold_timer = 90
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr5_g1_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr5_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
        self.vr_asn = 200
        self.vr_remote_as = 100
        self.exp_vr_bgp_rts = self.ecva_default_seg_ipv6_static_rts
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.exp_prefixes = self.ecva_default_seg_ipv6_static_rts[:5]
        self.bgp_comm = "100:200,101:201,101:202"
        self.new_bgp_comm = "100:200,101:201,101:202,101:203,101:204,101:205"
        self.bgp_med = "55"
        self.non_def_rtmap_outbound = "test_outbound_rtmap_tc37"
        self.new_static_rt = (lab_credentials.get('ip6_0039') + '/128')
        self.metric= "50"
        self.bgp_nhop, self.new_bgp_nhop = (lab_credentials.get('ip6_0790')), (lab_credentials.get('ip6_0792'))

    def test_37_bgp_ipv6_outbound_rt_map_fabric_prefixes_set_attributes(self):
        self.systemVxoaBgpIPv6()
        self.step.genStep("Create outbound route-map matching sdwan_fabric prefixes {} and "
                          "set MED value as {} ".format(self.exp_prefixes, self.bgp_med))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare",  bgp_med=self.bgp_med, prefix="|".join(self.exp_prefixes))
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.non_def_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(10)
        self.step.genStep("Verify matching fabric prefixes {}  redistributed to "
                          "VR {} with med {}".format([prefix.split('/')[0] for prefix in self.exp_prefixes],
                                                     self.bgp_vr['name'], self.bgp_med))
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_prefixes],
                                                metric=self.bgp_med, vr=True)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True)
        self.step.genStep("Modify the med value to {}  in outbound route-map and verify it is applied to the"
                          " prefixes immediately in VR {}".format("60", self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare",  bgp_med="60", prefix="|".join(self.exp_prefixes))
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_prefixes],
                                                metric="60", vr=True)
        time.sleep(10)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True)
        self.step.genStep("Create outbound route-map matching sdwan_fabric prefixes {} and "
                          "set community value as {} ".format(self.exp_prefixes, self.bgp_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", bgp_community=self.bgp_comm,
                                     prefix="|".join(self.exp_prefixes))
        time.sleep(10)
        self.VerifyVrBgpCommunity(self.bgp_vr, self.exp_prefixes, self.bgp_comm.replace(',', ' '))
        self.step.genStep("Modify the community value to {}  in outbound route-map and verify it is applied to the"
                          " prefixes immediately in VR {}".format(self.new_bgp_comm, self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", bgp_community=self.new_bgp_comm,
                                     prefix="|".join(self.exp_prefixes))
        time.sleep(10)
        self.VerifyVrBgpCommunity(self.bgp_vr, self.exp_prefixes, self.new_bgp_comm.replace(',', ' '))
        self.step.genStep("Create outbound route-map matching sdwan_fabric prefixes {} and "
                          "set next-hop value as {} ".format(self.exp_prefixes, self.bgp_nhop))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", next_hop=self.bgp_nhop,
                                     prefix="|".join(self.exp_prefixes))
        time.sleep(10)
        self.VerifyVrBgpNexthop(self.bgp_vr, self.exp_prefixes, self.bgp_nhop)
        self.step.genStep("Modify the nhop value to {}  in outbound route-map and verify it is applied to the"
                          " prefixes immediately in VR {}".format(self.new_bgp_nhop, self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", next_hop=self.new_bgp_nhop,
                                     prefix="|".join(self.exp_prefixes))
        time.sleep(10)
        self.VerifyVrBgpNexthop(self.bgp_vr, self.exp_prefixes, self.new_bgp_nhop)
        self.step.genStep("Update the BGP peer configuration with next-hop-self and verify still the prefix in the VR"
                          "{} has the configured next-hop IP {}".format(self.bgp_vr['name'], self.new_bgp_nhop))
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=True, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.non_def_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(10)
        self.VerifyVrBgpNexthop(self.bgp_vr, self.exp_prefixes, self.new_bgp_nhop)

    def tearDown(self):
        try:
            self.removeStaticRoutesOnSp(self.ecva, prefixes=[self.new_static_rt])
            self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
