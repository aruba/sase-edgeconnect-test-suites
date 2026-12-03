import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_47_bgp_ipv6_inbound_rt_map_bgp_set_attributes
]
class test_47_bgp_ipv6_inbound_rt_map_bgp_set_attributes(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify inbound route map matching BGP and set attributes

    Steps:
        1)Enable eBGP bw the appliance ecvb(asn 100),vr5(asn 200) Using systemVxoaBgpIPv6().
        2)Create inbound route-map matching source protocol BGP and set action permit.
        3)Verify the route prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are present in the appliance ecvb.
        4)Create inbound route-map matching source protocol BGP and set action deny.
        5)Verify the route prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are not present in the appliance ecvb.
        6)Create inbound route-map matching source protocol BGP and set MED value as "!15".
        7)Verify the route prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are installed in appliance ecvb with MED value "115".
        8)Create inbound route-map matching source protocol BGP and set community "200:100,201:101,202:102".
        9)Verify the route prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are installed in appliance ecvb with community
          "200:100,201:101,202:102".
        10)Create inbound route-map matching source protocol BGP and set nhop 4001::20.
        11)Verify the route prefixes <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128 are installed in appliance ecvb with nhop as "<redacted-ip>".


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
        self.exp_vr_bgp_rts = self.ecvb_default_seg_ipv6_static_rts
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.exp_prefixes = self.vr5_ipv6_static_rts
        self.bgp_comm = "200:100,201:101,202:102"
        self.bgp_med = "115"
        self.rtmap_name = "tc47_inbound_rtmap"
        self.bgp_nhop = self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0]

    def test_47_bgp_ipv6_inbound_rt_map_bgp_set_attributes(self):
        self.systemVxoaBgpIPv6()
        self.step.genStep("Create bgp inbound route-map matching BGP and set permit")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name)
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.rtmap_name,
                            rtmap_outbound=self.peer_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(5)
        self.verifySpBgpRoutes(self.sp, self.exp_prefixes, self.default_segment, full_details=False)
        self.step.genStep("Create bgp inbound route-map matching BGP and set deny and "
                          "verify routes are not redistributed to the peer {}".format(self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, action="deny")
        self.verifySpBgpRoutes(self.sp, self.exp_prefixes, self.default_segment, full_details=False, negative=True)
        self.step.genStep("Create bgp inbound route-map matching BGP and set MED")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, bgp_med=self.bgp_med)
        self.step.genStep("Verify MED value for the routes {}".format(self.exp_prefixes))
        exp_data = self.expected_bgp_attributes(self.exp_prefixes, peer_ip=self.peer_ip, metric=int(self.bgp_med),
                                                local_inf=self.peer_local_interface)
        self.verifySpBgpRoutes(self.sp, exp_data, self.default_segment, True)
        self.step.genStep("Create bgp inbound route-map matching BGP and set community {}".format(self.bgp_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name,  bgp_community=self.bgp_comm)
        self.step.genStep("Verify Community value {} for the routes {}".format(self.bgp_comm, self.exp_prefixes))
        exp_data2 = self.expected_bgp_attributes(self.exp_prefixes, peer_ip=self.peer_ip,
                                                 community=self.bgp_comm, local_inf=self.peer_local_interface)
        self.verifySpBgpRoutes(self.sp, exp_data2, self.default_segment, True)

        self.step.genStep("Create bgp inbound route-map matching BGP and set nexthop {}".format(self.bgp_nhop))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, next_hop=self.bgp_nhop)
        self.step.genStep("Verify nexthop value {} for the routes {}".format(self.bgp_comm, self.exp_prefixes))
        exp_data3 = self.expected_bgp_attributes(self.exp_prefixes, peer_ip=self.bgp_nhop,
                                                 local_inf="lan1.10")
        self.verifySpBgpRoutes(self.sp, exp_data3, self.default_segment, True)

    def tearDown(self):
        try:
            self.config_bgp_route_map_sp(self.sp_id, type="inbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
