import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_46_bgp_ipv6_outbound_rt_map_sdwan_bgp_prefixes_set_attributes
]
class test_46_bgp_ipv6_outbound_rt_map_sdwan_bgp_prefixes_set_attributes(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify outbound route map matching SDWAN-BGP routes and prefixes.

    Steps:
        1)Enable eBGP bw the appliance ecvb(asn 100),vr5(asn 300) & acva(asn 400) and VR3(asn 300)
            Using systemVxoaBgpIPv6().
        2)Create outbound route-map in appliance ecvb matching source protocol as sdwan-bgp, prefixes '<redacted-ip>/128|
          <redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128' with set action permit.
        3)Verify the sdwan-bgp prefixes '<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128'
          are present in VR5.
        4)Create outbound route-map in appliance ecvb matching source protocol as sdwan-bgp, prefixes '<redacted-ip>/128|
          <redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128' with set action deny.
        5)Verify the sdwan-bgp prefixes '<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128'
          are not present in VR5.
        6)Enable tag BGP community in remote appliance ecva with community value "110:200".
        7)Create outbound route-map in appliance ecvb matching source protocol as sdwan-bgp,community filter "110:200".
        8)Verify the sdwan-bgp prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" are present in VR5 with community value 110:200.
        9)Create outbound route-map in appliance ecvb matching source protocol as sdwan-bgp,community filter "110:200"
          with set action deny.
        10)Verify the sdwan-bgp prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" are not present in VR5.
        11)Create outbound route-map in appliance ecvb matching source protocol as sdwan-bgp,community filter "110:200",
          prefixes '<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128', with set MED "30", community
          "221:101".
        12)Verify the sdwan-bgp prefixes '<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128' are present
          in VR5 with MED value 30 and community value "110:200 221:101"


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
        self.peer_sp_rtr_id = (lab_credentials.get('ip_0120'))
        self.sp_id = self.sps.index(self.sp)
        self.segment = self.default_segment
        self.sp_asn = 100
        self.peer_sp_asn = 400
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
        self.remote_sp_bgp_vr = self.vrs[1]
        self.vr_bgp_neighbor = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
        self.remote_sp_vr_bgp_neighbor = self.drive_data['ecva_wan2_ipv6'][0].split("/")[0]
        self.vr_asn = 200
        self.vr_remote_as = 100
        self.remote_sp_peer_asn = 300
        self.exp_vr_bgp_rts = self.ecva_default_seg_ipv6_static_rts
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.bgp_comm = "221:101"
        self.exp_prefixes = self.vr3_ipv6_static_rts
        self.peer_sp_tag_comm = "110:200"
        self.bgp_med = "30"
        self.rtmap_name = "tc46_v6_outbound_rtmap"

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

    def test_46_bgp_ipv6_outbound_rt_map_sdwan_bgp_prefixes_set_attributes(self):
        self.systemVxoaBgpIPv6()
        self.step.genStep("Create outbound route-map matching SDWAN-BGP and prefixes {} with"
                          " set permit".format(self.exp_prefixes[:5]))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     src_proto="ss-bgp", prefix="|".join(self.exp_prefixes[:5]))
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.rtmap_name, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(15)
        self.step.genStep("Verify SDWAN-BGP routes {}  redistributed to VR {}".format(self.exp_prefixes[:5],
                                                                                      self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes[:5], full_details=False)
        self.step.genStep("Modify outbound route-map matching SDWAN-BGP and prefixes {} with "
                          "action deny".format(self.exp_prefixes[:5]))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     src_proto="ss-bgp", action="deny", prefix="|".join(self.exp_prefixes[:5]))
        time.sleep(20)
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes[:5], full_details=False, negative=True)
        self.step.genStep("Enable tag BGP community in remote appliance")
        subnet_data = {"auto_subnet": {"vrf": {
                                                self.get_segment_id(self.segment):{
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
        self.step.genStep("Create outbound route-map matching SDWAN-BGP and {} with"
                          "action permit ".format(self.exp_prefixes, self.peer_sp_tag_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     src_proto="ss-bgp", comm_flt=self.peer_sp_tag_comm)
        time.sleep(20)
        self.step.genStep("Verify matching community routes {} are redistributed to peer".format(self.exp_prefixes))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False)
        self.VerifyVrBgpCommunity(self.bgp_vr, self.exp_prefixes, self.peer_sp_tag_comm)
        self.step.genStep("Create outbound route-map matching SDWAN-BGP and {} with"
                          "action deny ".format(self.exp_prefixes, self.peer_sp_tag_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     src_proto="ss-bgp", comm_flt=self.peer_sp_tag_comm, action="deny")
        time.sleep(15)
        self.step.genStep("Verify matching community routes {} are not redistributed "
                          "to the peer".format(self.exp_prefixes))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes[:5], full_details=False, negative=True)
        self.step.genStep('Create outbound route-map matching SDWAN-BGP, Prefix {} , community {} with set action '
                          'permit, set MED {}, set community {}'.format(self.exp_prefixes[:5], self.peer_sp_tag_comm,
                                                                        self.bgp_med, self.bgp_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     src_proto="ss-bgp", comm_flt=self.peer_sp_tag_comm, bgp_med=self.bgp_med,
                                     prefix="|".join(self.exp_prefixes[:5]), bgp_community=self.bgp_comm)
        time.sleep(15)
        self.step.genStep("Verify matching routes {} are redistributed to the peer".format(self.exp_prefixes[:5]))
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_prefixes[:5]],
                                                metric=self.bgp_med, admin_distance="20", vr=True)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True)
        self.VerifyVrBgpCommunity(self.bgp_vr, self.exp_prefixes[:5], self.peer_sp_tag_comm+' '+self.bgp_comm)

    def tearDown(self):
        subnet_data = {"auto_subnet": {"vrf": {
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
        response = appliancePostBySp(RestURL.SYSTEM, subnet_data, self.peer_sp)
        self.step.genInfo(response)
        self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
        self.disableBgp(self.sp, self.default_segment)
        self.disableBgp(self.peer_sp, self.default_segment)
        self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
        self.configIPv6BgpOnVR(vr=self.remote_sp_bgp_vr, remove=True)
        self.step.genStep("Close VR sessions.")
        clearAllVRInfo(self.vrs)
        list(map(lambda x: x.close(), self.allspsessions))
