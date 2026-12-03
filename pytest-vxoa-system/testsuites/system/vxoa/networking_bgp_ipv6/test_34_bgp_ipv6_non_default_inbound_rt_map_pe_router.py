import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_34_bgp_ipv6_non_default_inbound_rt_map_pe_router
]
class test_34_bgp_ipv6_non_default_inbound_rt_map_pe_router(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify non-default inbound routemap when peer type is PE-router
    Steps:
        1)Enable iBGP bw the appliance ecvb(asn 100) and vr5(asn 100) with peer type as PE- Using systemVxoaBgpIPv6().
        2)Verify routes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
         <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" received from VR5 which is PE are not redistributed to SDWAN fabric.
        3)Configure VR5 to send routes to ecvb with community value "221:101".
        4)Modify the non-default inbound route-map as:
            -Match multiple prefixes  <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 and community 221:101
          and verify the BGP routes on the appliance ecvb should only have matching prefixes.
        5)Modify the non-default inbound route-map as:
            -Match multiple prefixes  <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 and community 221:101
            -Set MED as "250", community append "100:200,101:201,102:202,103:203,104:204,105:205"
          and verify MED and community attributes on the appliance for the matching prefixes.
        6)Modify the non-default inbound route-map as:
            -Match multiple prefixes  <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 and community 221:101
            -Set MED as "250", community override "100:200,101:201,102:202,103:203,104:204,105:205"
          and verify MED and community attributes on the appliance for the matching prefixes.
        7)Modify the non-default inbound route-map as:
            -Match multiple prefixes  <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 and community 221:101
            -Set MED as "250", community "remove"
          and verify MED and community attributes on the appliance for the matching prefixes.

    Test bed: SQA_Auto_VRF6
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
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.exp_vr_bgp_rts = self.ecvb_default_seg_ipv6_static_rts
        self.vr_community = "221:101"
        self.exp_prefixes = self.vr5_ipv6_static_rts[:3]
        self.bgp_comm = "100:200,101:201,102:202,103:203,104:204,105:205"
        self.bgp_med = "250"
        self.vr_bgp_conf = ["route-map map1 permit 10", "set community {}".format(self.vr_community), "exit",
                            "router bgp {}".format(str(self.vr_asn)), "address-family ipv6",
                            "neighbor {} route-map map1 out".format(self.vr_bgp_neighbor),
                            "neighbor {} send-community".format(self.vr_bgp_neighbor), "exit", "exit", "exit"]
        self.del_vr_bgp_conf = ["no route-map map1 permit 10", "exit"]
        self.non_def_rtmap_inbound = "test_inbound_rtmap_pe"

    def verifySpSdwanBgpRoutes(self, sp, received_from_sp, exp_routes, segment='Default', full_details=False):
        self.step.genStep('Verify  if no BGP routes  advertised to SD-WAN Fabric when Peer type is set to PE-router')
        act_routes = self.getSpSdwanRoutes(sp, received_from_sp, segment, full_details)
        self.step.genInfo('Expected BGP SD-wan routes on the appliance "%s" are: %s' % (sp['name'], exp_routes))
        assert_true(all(map(lambda x: True if x not in act_routes else False, self.non_exp_sp_sdwan_bgp_rts)), 'Non Expected BGP Sdwan routes are preset on the appliance %s.' % sp['name'])

    def test_34_bgp_ipv6_non_default_inbound_rt_map_pe_router(self):
        self.systemVxoaBgpIPv6()
        self.ConfigVR(self.vr_bgp_conf, VR=self.bgp_vr)
        self.step.genStep("Modify bgp default inbound route-map matching multiple prefixes {} and community"
                          " {}".format(self.exp_prefixes, self.vr_community))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_inbound,
                                     prefix="|".join(self.exp_prefixes), comm_flt=self.vr_community)
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.non_def_rtmap_inbound,
                            rtmap_outbound=self.peer_pe_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(40)
        exp_data = self.expected_bgp_attributes(self.exp_prefixes, peer_ip=self.peer_ip, admin_distance=200,
                                                local_inf=self.peer_local_interface, community=self.vr_community,
                                                metric=250)
        self.step.genStep("Verify BGP routes with only match attributes configured in default route-map")
        self.verifySpBgpRoutes(self.sp, exp_data, self.default_segment, True)
        self.step.genStep("Modify bgp default inbound route-map with set MED,localpref, community")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_inbound,
                                     prefix="|".join(self.exp_prefixes), comm_flt=self.vr_community,
                                     bgp_med=self.bgp_med, bgp_community=self.bgp_comm)
        exp_data2 = self.expected_bgp_attributes(self.exp_prefixes, peer_ip=self.peer_ip, metric=int(self.bgp_med),
                                                 local_inf=self.peer_local_interface, admin_distance=200,
                                                 community=self.bgp_comm + ',' + self.vr_community)
        time.sleep(40)
        self.step.genStep("Verify BGP routes with set attributes configured in default route-map")
        self.verifySpBgpRoutes(self.sp, exp_data2, self.default_segment, True)
        self.step.genStep("Modify bgp default inbound route-map set community with override")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_inbound,
                                     prefix="|".join(self.exp_prefixes), comm_flt=self.vr_community,
                                     bgp_med=self.bgp_med, bgp_community=self.bgp_comm, comm_action="override")
        for data in exp_data2:
            data["community"] = self.bgp_comm
        time.sleep(40)
        self.step.genStep("Verify BGP routes with set attributes community-override")
        self.verifySpBgpRoutes(self.sp, exp_data2, self.default_segment, True)
        self.step.genStep("Modify bgp default inbound route-map set community with override")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_inbound,
                                     prefix="|".join(self.exp_prefixes), comm_flt=self.vr_community,
                                     bgp_med=self.bgp_med, bgp_community=self.bgp_comm, comm_action="remove")
        for data in exp_data2:
            data["community"] = ''
        time.sleep(40)
        self.step.genStep("Verify BGP routes with set attributes community-override")
        self.verifySpBgpRoutes(self.sp, exp_data2, self.default_segment, True)

    def tearDown(self):
        try:
            self.ConfigVR(self.del_vr_bgp_conf, VR=self.bgp_vr)
            self.config_bgp_route_map_sp(self.sp_id, type="inbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)
