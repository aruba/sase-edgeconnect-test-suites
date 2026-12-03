import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_49_bgp_ipv6_inbound_rt_map_bgp_community_set_attributes
]
class test_49_bgp_ipv6_inbound_rt_map_bgp_community_set_attributes(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify inbound route map matching BGP, Community and set attributes(MED, community, nexthop)

    Steps:
        1)Enable eBGP bw the appliance ecvb(asn 100),vr5(asn 200) Using systemVxoaBgpIPv6().
        2)Configure VR5 to send routes with community tag  "511:111".
        3)Create inbound route-map matching source protocol BGP,community "511:111" and set MED 125.
        4)Verify the route prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are installed in appliance ecvb with MED value "125
          and community "511:111".
        5)Create inbound route-map matching source protocol BGP,community "511:111" and set community
          "400:100,401:101,402:102".
        6)Verify the route prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are installed in appliance ecvb with community value
          "400:100,401:101,402:102 511:111".
        7)Create inbound route-map matching source protocol BGP,community "511:111" and set nhop as "<redacted-ip>"
        8)Verify the route prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are installed in appliance ecvb with nhop value as
          4001::20.
        10)Create inbound route-map matching source protocol BGP,community "511:111",prefixes '<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|
          <redacted-ip>/128|<redacted-ip>/128' ans set BGP MED 125,community "400:100,401:101,402:102" and nexthop as 4001::20.
        11)Verify the route prefixes '<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128|<redacted-ip>/128" are installed in
          the appliance ecvb with configured set attributes.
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
        self.exp_vr_bgp_rts = self.ecvb_default_seg_ipv6_static_rts
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.exp_prefixes = self.vr5_ipv6_static_rts
        self.vr_comm = "511:111"
        self.bgp_comm = "400:100,401:101,402:102"
        self.bgp_med = "125"
        self.rtmap_name = "tc49_inbound_rtmap"
        self.bgp_nhop = self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]
        self.vr_bgp_conf = ["route-map map1 permit 10", "set community {}".format(self.vr_comm),
                            "exit", "router bgp {}".format(str(self.vr_asn)), "address-family ipv6",
                            "neighbor {} route-map map1 out".format(self.vr_bgp_neighbor),
                            "neighbor {} send-community".format(self.vr_bgp_neighbor), "exit", "exit",
                            "exit"]
        self.del_vr_bgp_conf = ["no route-map map1 permit 10", "exit"]

    def test_49_bgp_ipv6_inbound_rt_map_bgp_community_set_attributes(self):
        self.systemVxoaBgpIPv6()
        self.ConfigVR(self.vr_bgp_conf, VR=self.bgp_vr)
        self.step.genStep("Create bgp inbound route-map matching BGP, community {} and set "
                          "permit, MED {}".format(self.vr_comm, self.bgp_med))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, comm_flt=self.vr_comm,
                                     bgp_med=self.bgp_med)
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.rtmap_name,
                            rtmap_outbound=self.peer_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(20)
        self.step.genStep("Verify MED value for the routes {}".format(self.exp_prefixes))
        exp_data = self.expected_bgp_attributes(self.exp_prefixes, peer_ip=self.peer_ip, metric=int(self.bgp_med),
                                                local_inf=self.peer_local_interface, community=self.vr_comm)
        self.verifySpBgpRoutes(self.sp, exp_data, self.default_segment, True)

        self.step.genStep("Create inbound route-map matching BGP,Community {} and "
                          "permit, set community value as {} ".format(self.vr_comm, self.bgp_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name,
                                     src_proto="bgp", bgp_community=self.bgp_comm, comm_flt=self.vr_comm)
        time.sleep(15)
        self.step.genStep("Verify Community value {} for the routes {}".format(self.bgp_comm, self.exp_prefixes))
        exp_data2 = self.expected_bgp_attributes(self.exp_prefixes, peer_ip=self.peer_ip,
                                                 community=self.bgp_comm+','+self.vr_comm,
                                                 local_inf=self.peer_local_interface)
        self.verifySpBgpRoutes(self.sp, exp_data2, self.default_segment, True)

        self.step.genStep("Create inbound route-map matching BGP,Community {} and "
                          "set next-hop value as {} ".format(self.vr_comm, self.bgp_nhop))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name,
                                     src_proto="bgp", comm_flt=self.vr_comm, next_hop=self.bgp_nhop)
        time.sleep(20)
        self.step.genStep("Verify nexthop value {} for the routes {}".format(self.bgp_comm, self.exp_prefixes))
        exp_data3 = self.expected_bgp_attributes(self.exp_prefixes, community=self.vr_comm, peer_ip=self.bgp_nhop,
                                                 local_inf="lan1.10")
        self.verifySpBgpRoutes(self.sp, exp_data3, self.default_segment, True)
        self.step.genStep("Create inbound route-map matching BGP, prefixes {},Community {} and "
                          "set MED {}, community {}& next-hop {} ".format(self.exp_prefixes[:5], self.vr_comm,
                                                                          self.bgp_med, self.bgp_comm, self.bgp_nhop))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name,
                                     prefix="|".join(self.exp_prefixes[:5]), src_proto="bgp", bgp_med=self.bgp_med,
                                     bgp_community=self.bgp_comm, comm_flt=self.vr_comm, next_hop=self.bgp_nhop)
        time.sleep(20)
        self.step.genStep("Verify the attributes MED, nhop, community for prefixes {}".format(self.exp_prefixes[:5]))
        exp_data4 = self.expected_bgp_attributes(self.exp_prefixes[:5], metric=int(self.bgp_med),peer_ip=self.bgp_nhop,
                                                 community=self.bgp_comm+','+self.vr_comm, local_inf="lan1.10")
        self.verifySpBgpRoutes(self.sp, exp_data4, self.default_segment, True)
        self.step.genStep("Verify the other prefixes {} are not present in the appliance"
                          " {}".format(self.exp_prefixes[5:], self.sp['name']))
        self.verifySpBgpRoutes(self.sp, self.exp_prefixes[5:], self.default_segment, full_details=False, negative=True)

    def tearDown(self):
        try:
            self.ConfigVR(self.del_vr_bgp_conf, VR=self.bgp_vr)
            self.config_bgp_route_map_sp(self.sp_id, type="inbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
