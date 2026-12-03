import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_38_bgp_ipv6_outbound_rt_map_fabric_community_set_attributes
]
class test_38_bgp_ipv6_outbound_rt_map_fabric_community_set_attributes(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify outbound route map matching sdwan-fabric routes and community.

    Steps:
        1)Enable tag BGP community in remote appliance ecva with community value "38:100".
        2)Enable eBGP bw the appliance ecvb(asn 100) and vr5(asn 200) Using systemVxoaBgpIPv6().
        3)Enable eBGP bw the appliance ecva(asn 400) and vr3(asn 300) Using systemVxoaBgpIPv6().
        4)Create outbound route-map matching "SDWAN-FABRIC", prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128", community filter "38:100" and set MED "55"
        3)Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" MED
         value in the VR5 should be 55.
        4)Verify the SDWAN-BGP routes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" are not present in VR5 even though the community matches.
        5)Modify the MED value to "60" in the route-map and Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128" MED value in the VR5 should be 60.
        6)Create outbound route-map matching "SDWAN-FABRIC", prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128", community filter "38:100" and set community "100:200,101:201,101:202,101:203,
          101:204,101:205".
        7)Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" community
          value in VR5 should be "38:100,100:200,101:201,101:202,101:203,101:204,101:205".
        8)Create outbound route-map matching "SDWAN-FABRIC", prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128", community filter "38:100" and  set nhop value "<redacted-ip>"
        9)Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" nhop
          value in VR5 should be "<redacted-ip>".
        10)Create outbound route-map matching "SDWAN-FABRIC", prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128", community filter "38:100" and  set as_prepend count 10.
        11)Verify the prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" as-path
          value in VR5 should be "100 100 100 100 100 100 100 100 100 100 100"

    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan2 and VR5 g1, default segment

    Category/group: Routing
    Feature: BGP IPv6
    author: sselvarajan
    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][4], self.drive_data['vrs'][2]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.peer_sp = self.ecva
        self.sp_id = self.sps.index(self.sp)
        self.segment = self.default_segment
        self.sp_asn = 100
        self.peer_sp_asn = 400
        self.peer_sp_rtr_id = (lab_credentials.get('ip_2427'))
        self.peer_ip = self.drive_data['vr5_g1_ipv6'][0].split("/")[0]
        self.remote_sp_peer_ip = self.drive_data['vr3_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'lan2'
        self.remote_sp_peer_lcl_intf = "wan2"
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
        self.remote_sp_peer_asn = 300
        self.remote_sp_bgp_vr = self.vrs[1]
        self.exp_vr_bgp_rts = self.ecva_default_seg_ipv6_static_rts
        self.non_exp_rts = self.vr3_ipv6_static_rts
        self.remote_sp_vr_bgp_neighbor = self.drive_data['ecva_wan2_ipv6'][0].split("/")[0]
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.exp_prefixes = self.ecva_default_seg_ipv6_static_rts[:5]
        self.lcl_bgp_comm = "110:210"
        self.bgp_comm = "100:200,101:201,101:202,101:203,101:204,101:205"
        self.bgp_med = "55"
        self.non_def_rtmap_outbound = "test_outbound_rtmap_tc38"
        self.new_static_rt = (lab_credentials.get('ip6_0039') + '/128')
        self.metric= "50"
        self.bgp_nhop, self.new_bgp_nhop = (lab_credentials.get('ip6_0790')), (lab_credentials.get('ip6_0792'))
        self.peer_sp_tag_comm = "38:100"
        self.remote_vr_bgp_conf = ["route-map map1 permit 10", "set community {}".format(self.peer_sp_tag_comm),
                                   "exit", "router bgp {}".format(str(self.remote_sp_peer_asn)), "address-family ipv6",
                                   "neighbor {} route-map map1 out".format(self.remote_sp_vr_bgp_neighbor),
                                   "neighbor {} send-community".format(self.remote_sp_vr_bgp_neighbor), "exit", "exit",
                                   "exit"]
        self.del_remote_vr_bgp_conf = ["no route-map map1 permit 10", "exit"]

    def before(self):
        self.step.genInfo("Configuring BGP in the remote appliance {}".format(self.peer_sp['name']))
        self.configBgpOnSp(self.peer_sp, segment=self.default_segment, asn=self.peer_sp_asn, rtr_id=self.peer_sp_rtr_id,
                           graceful_restart=self.graceful_restart, max_restart_time=self.max_restart_time,
                           stale_path_time=self.stale_path_time, as_path_propagate=self.as_path_propagate,
                           log_bgp_update_msgs=self.log_bgp_update_msgs, enable_gms_marked=self.enable_gms_marked)
        self.addBgpPeerOnSP(self.peer_sp, segment=self.default_segment, peer_ip=self.remote_sp_peer_ip,
                            directly_connected=False, local_interface=self.remote_sp_peer_lcl_intf,
                            peer_asn=self.remote_sp_peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.peer_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        self.configIPv6BgpOnVR(self.remote_sp_bgp_vr, self.remote_sp_vr_bgp_neighbor, multi_hop=True,
                               max_hop_cnt=2,
                               vr_asn=self.remote_sp_peer_asn, remote_as=self.peer_sp_asn,
                               redistribute=self.vr_redistribute, password=self.vr_md5_pwd)

        assert_true(self.isBgpPeersStateEstablished(self.peer_sp, [self.drive_data['vr3_g1_ipv6'][0].split("/")[0]],
                                                    self.default_segment))
        self.ConfigVR(self.remote_vr_bgp_conf, VR=self.remote_sp_bgp_vr)

    def test_38_bgp_ipv6_outbound_rt_map_fabric_community_set_attributes(self):
        self.step.genStep("Enable tag BGP community in remote appliance")
        subnet_data = {"auto_subnet": {"vrf": {
            self.get_segment_id(self.segment): {
                "add_local_lan": True,
                "add_local_wan": True,
                "add_local_metric": 50,
                "add_local_asn": False,
                "local_asn_filter": False,
                "add_local_communities": True,
                "local_communities": self.peer_sp_tag_comm,
                "rtmap_to_subshare": "default_rtmap_to_subsh"}
        }}}
        response = appliancePostBySp(RestURL.SYSTEM, subnet_data, self.peer_sp)
        self.step.genInfo(response)
        self.systemVxoaBgpIPv6()

        self.step.genStep("Create outbound route-map matching sdwan_fabric routes {} and community {} "
                          "set MED value as {} ".format(self.exp_vr_bgp_rts, self.peer_sp_tag_comm, self.bgp_med))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", bgp_med=self.bgp_med, comm_flt=self.peer_sp_tag_comm)
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.non_def_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(5)
        self.step.genStep("Verify matching fabric prefixes {}  redistributed to "
                          "VR {} with med {}".format([prefix.split('/')[0] for prefix in self.exp_vr_bgp_rts],
                                                     self.bgp_vr['name'], self.bgp_med))
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_vr_bgp_rts],
                                                metric=self.bgp_med, vr=True)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True)
        self.VerifyVrBgpCommunity(self.bgp_vr, self.exp_prefixes, self.peer_sp_tag_comm)
        self.step.genStep("Verify SDWAN-BGP routes {} having same community {} are not redistributed to "
                          "peer {}".format(self.non_exp_rts, self.peer_sp_tag_comm, self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.non_exp_rts, full_details=False, negative=True)
        self.step.genStep("Modify the med value to {}  in outbound route-map and verify it is applied to the"
                          " prefixes immediately in VR {}".format("60", self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare",  bgp_med="60", comm_flt=self.peer_sp_tag_comm)
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_vr_bgp_rts],
                                                metric="60", vr=True)
        time.sleep(5)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True)
        self.step.genStep("Create outbound route-map matching sdwan_fabric {}, community {} and "
                          "set community value as {} ".format(self.exp_vr_bgp_rts, self.peer_sp_tag_comm, self.bgp_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", bgp_community=self.bgp_comm, comm_flt=self.peer_sp_tag_comm)
        time.sleep(5)
        self.VerifyVrBgpCommunity(self.bgp_vr, self.exp_vr_bgp_rts,
                                  self.peer_sp_tag_comm+' '+self.bgp_comm.replace(',', ' '))
        self.step.genStep("Verify SDWAN-BGP routes {} having same community {} are not redistributed to "
                          "peer {}".format(self.non_exp_rts, self.peer_sp_tag_comm, self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.non_exp_rts, full_details=False, negative=True)
        self.step.genStep("Create outbound route-map matching sdwan_fabric {}, community {} and "
                          "set next-hop value as {} ".format(self.exp_vr_bgp_rts, self.peer_sp_tag_comm, self.bgp_nhop))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", comm_flt=self.peer_sp_tag_comm, next_hop=self.bgp_nhop)
        time.sleep(5)
        self.VerifyVrBgpNexthop(self.bgp_vr, self.exp_vr_bgp_rts, self.bgp_nhop)
        self.step.genStep("Create outbound route-map matching sdwan-fabric {}, community {} and "
                          "set as-prepend count value as {} ".format(self.exp_vr_bgp_rts, self.peer_sp_tag_comm, "10"))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", as_prepend="10", comm_flt=self.peer_sp_tag_comm)
        time.sleep(5)
        self.step.genStep("Verify as_prepend in the peer")
        self.VerifyVrBgpAsPath(self.bgp_vr, self.exp_vr_bgp_rts, 10, str(self.sp_asn), rt_type="sdwan")

    def tearDown(self):
        try:
            del_subnet_data = {"auto_subnet": {"vrf": {
                self.get_segment_id(self.segment): {
                    "add_local_lan": True,
                    "add_local_wan": True,
                    "add_local_metric": 50,
                    "add_local_asn": False,
                    "local_asn_filter": False,
                    "add_local_communities": False,
                    "local_communities": "",
                    "rtmap_to_subshare": "default_rtmap_to_subsh"}
            }}}
            response = appliancePostBySp(RestURL.SYSTEM, del_subnet_data, self.peer_sp)
            self.step.genInfo(response)
            self.ConfigVR(self.del_remote_vr_bgp_conf, VR=self.remote_sp_bgp_vr)
            self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            self.disableBgp(self.peer_sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
