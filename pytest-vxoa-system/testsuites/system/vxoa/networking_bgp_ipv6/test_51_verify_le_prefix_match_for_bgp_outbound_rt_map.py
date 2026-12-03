import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_51_verify_le_prefix_match_for_bgp_outbound_rt_map
]
class test_51_verify_le_prefix_match_for_bgp_outbound_rt_map(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify outbound route map matching prefixes in le,ge routes.

    Steps:
        1)Configure eBGP bw appliance ecvb(asn 100),vr5(200) vr4(300).
        2)Configure eBGP in the remote appliance ecva(asn 400) and VR3(asn 300).
        3)Configure static routes in VR4,ecva,ecvb and VR3.
        4)Create outbound route-map matching source protocol bgp,prefix '<redacted-ip>/51 le 54' in appliance ecvb.
        5)Verify '<redacted-ip>/51', '<redacted-ip>/52', '<redacted-ip>/53', '<redacted-ip>/54' are present in VR5 and Verify '<redacted-ip>/55',
          '<redacted-ip>/56' are not present in VR5.
        5)Create outbound route-map matching source protocol local and prefix '<redacted-ip>/51 le 54'in appliance ecvb.
        6)Verify '<redacted-ip>/51', '<redacted-ip>/52', '<redacted-ip>/53', '<redacted-ip>/54' are present in VR5 and verify '<redacted-ip>/55', '<redacted-ip>/56'
          are not present in VR5.
        7)Create outbound route-map matching source protocol SDWAN-Local/Static,prefixes <redacted-ip>/51 ge 53 ge in appliance
          ecvb.
        8)Verify prefixes '<redacted-ip>/53', '<redacted-ip>/54', '<redacted-ip>/55', '<redacted-ip>/56'are present in VR5 and '<redacted-ip>/51', '<redacted-ip>/52'
          prefixes are not present in VR5.
        9)Create outbound route-map matching source protocol SDWAN-BGP,prefixes <redacted-ip>/51 ge 53 in appliance ecvb.
        10)Verify prefixes '<redacted-ip>/53', '<redacted-ip>/54', '<redacted-ip>/55', '<redacted-ip>/56' are present in VR5 and prefixes
          '<redacted-ip>/51', '<redacted-ip>/52' are not present in VR5.
        11)Create outbound route-map matching source protocol BGP, prefixes <redacted-ip>/51 ge 52 le 55 in appliance ecvb.
        12)Verify prefixes '<redacted-ip>/52', '<redacted-ip>/53', '<redacted-ip>/54', '<redacted-ip>/55' are present in VR5 and prefixes
          '<redacted-ip>/51', '<redacted-ip>/56' are not present in VR5.
        13)Create outbound route-map matching source protocol local and prefix '<redacted-ip>/51 ge 52 le 55' in appliance ecvb.
        14)Verify prefixes '<redacted-ip>/52', '<redacted-ip>/53', '<redacted-ip>/54', '<redacted-ip>/55' are present in VR5 and prefixes
          '<redacted-ip>/51', '<redacted-ip>/56' are not present.
        15)Create outbound route-map matching source protocol SDWAN-local/static, prefixes '<redacted-ip>/51 ge 52 le 55' in
          appliance ecvb.
        16)Verify prefixes '<redacted-ip>/52', '<redacted-ip>/53', '<redacted-ip>/54', '<redacted-ip>/55' are present in VR5 and prefixes
          '<redacted-ip>/51', '<redacted-ip>/56' are not present in VR5.
        17)Create outbound routemap matching source protocol SDWAN-BGP,prefixes <redacted-ip>/51 ge 52 le 55 in appliance ecvb.
        18)Verify prefixes ['<redacted-ip>/52', '<redacted-ip>/53', '<redacted-ip>/54', '<redacted-ip>/55' are present in VR5 and prefixes
          '<redacted-ip>/51', '<redacted-ip>/56' are not present in VR5.

    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan2 and VR5 g1, default segment

    Category/group: Routing
    Feature: BGP IPv6
    author: sselvarajan
    """
    def init(self):
        self.vr_names = [self.drive_data['vrs'][4], self.drive_data['vrs'][2], self.drive_data['vrs'][3]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.peer_sp = self.ecva
        self.peer_sp_rtr_id = (lab_credentials.get('ip_0120'))
        self.sp_id = self.sps.index(self.sp)
        self.segment = self.default_segment
        self.sp_asn = 100
        self.peer_sp_asn = 400
        self.peer_asn2 = 300
        self.peer_ip = self.drive_data['vr5_g1_ipv6'][0].split("/")[0]
        self.peer_ip2 = self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]
        self.remote_sp_peer_ip = self.drive_data['vr3_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'lan2'
        self.peer_local_interface2 = 'lan1.10'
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
        self.bgp_vr2 = self.vrs[2]
        self.exp_vr_bgp_rts = self.ecva_default_seg_ipv6_static_rts
        self.vr2_bgp_neighbor = self.drive_data['ecvb_lan1.10_ipv6'][0].split("/")[0]
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.exp_prefixes = self.vr3_ipv6_static_rts
        self.rtmap_name = "tc51_outbound_rtmap"

    def before(self):
        self.step.genInfo("Configuring BGP in the remote SP to get BGP routes in the"
                          " appliance {}".format(self.peer_sp['name']))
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

    def test_51_verify_le_prefix_match_for_bgp_outbound_rt_map(self):
        self.confIPv6StaticRtsInVr(self.bgp_vr2, [{'route': x, 'nh': 'Null0'} for x in self.vr4_ipv6_other_nw])
        self.addIPv6StaticRoutesOnSp(self.ecvb, prefixes=self.ecvb_def_seg_ipv6_other_nw)
        self.addIPv6StaticRoutesOnSp(self.ecva, prefixes=self.ecva_def_seg_ipv6_other_nw)
        self.confIPv6StaticRtsInVr(self.remote_sp_bgp_vr, [{'route': x, 'nh': 'Null0'} for x in self.vr3_ipv6_other_nw])
        self.systemVxoaBgpIPv6()
        self.step.genStep("Create BGP outbound route-map matching BGP prefixes {} le"
                          " ".format(self.vr4_ipv6_other_nw[0] + ' le 54'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.vr4_ipv6_other_nw[0] + ' le 54', src_proto='bgp')
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.rtmap_name, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(20)
        self.step.genStep("Verify BGP routes: {} are present in the VR5".format(self.vr4_ipv6_other_nw[:4]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr4_ipv6_other_nw[:4], full_details=False, connected=True)
        self.step.genStep("Verify BGP routes: {} are not present in the VR5".format(self.vr4_ipv6_other_nw[4:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr4_ipv6_other_nw[4:], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching Local/Static prefixes {} le"
                          " ".format(self.ecvb_def_seg_ipv6_other_nw[0] + ' le 54'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.ecvb_def_seg_ipv6_other_nw[0] + ' le 54', src_proto="local")
        time.sleep(20)
        self.step.genStep("Verify local/static routes: {} are present in the VR5".format(self.ecvb_def_seg_ipv6_other_nw[:4]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecvb_def_seg_ipv6_other_nw[:4], full_details=False, connected=True)
        self.step.genStep("Verify local/static routes: {} are not present in the VR5".format(self.ecvb_def_seg_ipv6_other_nw[4:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecvb_def_seg_ipv6_other_nw[4:], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching SDWAN-Local/Static prefixes {} le"
                          " ".format(self.ecva_def_seg_ipv6_other_nw[0] + ' le 54'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.ecva_def_seg_ipv6_other_nw[0] + ' le 54', src_proto="subshare")
        time.sleep(20)
        self.step.genStep("Verify SDWAN-Local/static routes: {} are present in the "

                          "VR5".format(self.ecva_def_seg_ipv6_other_nw[:4]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecva_def_seg_ipv6_other_nw[:4], full_details=False, connected=True)
        self.step.genStep("Verify SDWAN-Local/static routes: {} are not present in the "
                          "VR5".format(self.ecva_def_seg_ipv6_other_nw[4:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecva_def_seg_ipv6_other_nw[4:], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching SDWAN-BGP prefixes {} le"
                          " ".format(self.vr3_ipv6_other_nw[0] + ' le 54'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.vr3_ipv6_other_nw[0] + ' le 54', src_proto="ss-bgp")
        time.sleep(20)
        self.step.genStep("Verify SDWAN-BGP routes: {} are present in the "
                          "VR5".format(self.vr3_ipv6_other_nw[:4]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr3_ipv6_other_nw[:4], full_details=False, connected=True)
        self.step.genStep("Verify SDWAN-BGP routes: {} are not present in the "
                          "VR5".format(self.vr3_ipv6_other_nw[4:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr3_ipv6_other_nw[4:], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching BGP prefixes {} ge"
                          " ".format(self.vr4_ipv6_other_nw[0] + ' ge 53'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.vr4_ipv6_other_nw[0] + ' ge 53', src_proto='bgp')
        time.sleep(20)
        self.step.genStep("Verify BGP routes: {} are present in the VR5".format(self.vr4_ipv6_other_nw[2:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr4_ipv6_other_nw[2:], full_details=False, connected=True)
        self.step.genStep("Verify BGP routes: {} are not present in the VR5".format(self.vr4_ipv6_other_nw[:2]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr4_ipv6_other_nw[:2], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching Local/Static prefixes {} ge"
                          " ".format(self.ecvb_def_seg_ipv6_other_nw[0] + ' ge 53'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.ecvb_def_seg_ipv6_other_nw[0] + ' ge 53', src_proto="local")
        time.sleep(20)
        self.step.genStep(
            "Verify local/static routes: {} are present in the VR5".format(self.ecvb_def_seg_ipv6_other_nw[2:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecvb_def_seg_ipv6_other_nw[2:], full_details=False, connected=True)
        self.step.genStep("Verify local/static routes: {} are not present in the VR5".format(
            self.ecvb_def_seg_ipv6_other_nw[2:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecvb_def_seg_ipv6_other_nw[:2], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching SDWAN-Local/Static prefixes {} ge"
                          " ".format(self.ecva_def_seg_ipv6_other_nw[0] + ' ge 53'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.ecva_def_seg_ipv6_other_nw[0] + ' ge 53', src_proto="subshare")
        time.sleep(20)
        self.step.genStep("Verify SDWAN-Local/static routes: {} are present in the "
                          "VR5".format(self.ecva_def_seg_ipv6_other_nw[2:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecva_def_seg_ipv6_other_nw[2:], full_details=False, connected=True)
        self.step.genStep("Verify SDWAN-Local/static routes: {} are not present in the "
                          "VR5".format(self.ecva_def_seg_ipv6_other_nw[:2]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecva_def_seg_ipv6_other_nw[:2], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching SDWAN-BGP prefixes {} ge"
                          " ".format(self.vr3_ipv6_other_nw[0] + ' ge 53'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.vr3_ipv6_other_nw[0] + ' ge 53', src_proto="ss-bgp")
        time.sleep(20)
        self.step.genStep("Verify SDWAN-BGP routes: {} are present in the "
                          "VR5".format(self.vr3_ipv6_other_nw[2:]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr3_ipv6_other_nw[2:], full_details=False, connected=True)
        self.step.genStep("Verify SDWAN-BGP routes: {} are not present in the "
                          "VR5".format(self.vr3_ipv6_other_nw[:2]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr3_ipv6_other_nw[:2], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching BGP prefixes {} ge & le"
                          " ".format(self.vr4_ipv6_other_nw[0] + ' ge 52 le 55'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.vr4_ipv6_other_nw[0] + ' ge 52 le 55', src_proto='bgp')
        time.sleep(20)
        self.step.genStep("Verify BGP routes: {} are present in the VR5".format(self.vr4_ipv6_other_nw[1:5]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr4_ipv6_other_nw[1:5], full_details=False, connected=True)
        self.step.genStep("Verify BGP routes: {} are not present in the VR5".format(self.vr4_ipv6_other_nw[::5]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr4_ipv6_other_nw[::5], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching Local/Static prefixes {} ge & le"
                          " ".format(self.ecvb_def_seg_ipv6_other_nw[0] + ' ge 52 le 55'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.ecvb_def_seg_ipv6_other_nw[0] + ' ge 52 le 55', src_proto="local")
        time.sleep(20)
        self.step.genStep(
            "Verify local/static routes: {} are present in the VR5".format(self.ecvb_def_seg_ipv6_other_nw[1:5]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecvb_def_seg_ipv6_other_nw[1:5], full_details=False, connected=True)
        self.step.genStep("Verify local/static routes: {} are not present in the VR5".format(
            self.ecvb_def_seg_ipv6_other_nw[::5]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecvb_def_seg_ipv6_other_nw[::5], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching SDWAN-Local/Static prefixes {} ge & le"
                          " ".format(self.ecva_def_seg_ipv6_other_nw[0] + ' ge 52 le 55'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.ecva_def_seg_ipv6_other_nw[0] + ' ge 52 le 55', src_proto="subshare")
        time.sleep(20)
        self.step.genStep("Verify SDWAN-Local/static routes: {} are present in the "
                          "VR5".format(self.ecva_def_seg_ipv6_other_nw[1:5]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecva_def_seg_ipv6_other_nw[1:5], full_details=False, connected=True)
        self.step.genStep("Verify SDWAN-Local/static routes: {} are not present in the "
                          "VR5".format(self.ecva_def_seg_ipv6_other_nw[::5]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.ecva_def_seg_ipv6_other_nw[::5], full_details=False, connected=True,
                               negative=True)
        self.step.genStep("Create BGP outbound route-map matching SDWAN-BGP prefixes {} ge & le"
                          " ".format(self.vr3_ipv6_other_nw[0] + ' ge 52 le 55'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, type="outbound",
                                     prefix=self.vr3_ipv6_other_nw[0] + ' ge 52 le 55', src_proto="ss-bgp")
        time.sleep(20)
        self.step.genStep("Verify SDWAN-BGP routes: {} are present in the "
                          "VR5".format(self.vr3_ipv6_other_nw[1:5]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr3_ipv6_other_nw[1:5], full_details=False, connected=True)
        self.step.genStep("Verify SDWAN-BGP routes: {} are not present in the "
                          "VR5".format(self.vr3_ipv6_other_nw[::5]))
        self.verifyVrBgpRoutes(self.bgp_vr, self.vr3_ipv6_other_nw[::5], full_details=False, connected=True,
                               negative=True)

    def tearDown(self):
        try:
            self.confIPv6StaticRtsInVr(self.bgp_vr2, [{'route': x, 'nh': 'Null0'} for x in self.vr4_ipv6_other_nw],
                                       remove=True)
            self.confIPv6StaticRtsInVr(self.remote_sp_bgp_vr, [{'route': x, 'nh': 'Null0'} for x in self.vr3_ipv6_other_nw],
                                       remove=True)
            self.removeStaticRoutesOnSp(self.ecva, prefixes=self.ecva_def_seg_ipv6_other_nw)
            self.removeStaticRoutesOnSp(self.ecvb, prefixes=self.ecvb_def_seg_ipv6_other_nw)
            self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            self.disableBgp(self.peer_sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.configIPv6BgpOnVR(vr=self.bgp_vr2, remove=True)
            self.configIPv6BgpOnVR(vr=self.remote_sp_bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
