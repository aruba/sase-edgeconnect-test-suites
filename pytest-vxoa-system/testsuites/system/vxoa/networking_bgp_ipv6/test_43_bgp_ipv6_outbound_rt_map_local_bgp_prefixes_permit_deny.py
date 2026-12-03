import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_43_bgp_ipv6_outbound_rt_map_local_bgp_prefixes_permit_deny
]
class test_43_bgp_ipv6_outbound_rt_map_local_bgp_prefixes_permit_deny(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify outbound route map matching local learned BGP route prefixes.

    Steps:
        1)Enable eBGP bw the appliance ecvb(asn 200),vr5(asn 100) and vr4(asn 300)  Using systemVxoaBgpIPv6().
        2)Create outbound route-map matching source protocol as bgp and prefixes '<redacted-ip>/128','<redacted-ip>/128',
          '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128' with set action permit.
        3)Verify only the prefixes '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128' are
          present in VR5.
        4)Create outbound route-map matching source protocol as bgp and prefixes '<redacted-ip>/128','<redacted-ip>/128',
          '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128' with set action deny.
        5)Verify the prefixes '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128' are
          not present in VR5.
        6)Configure VR4 to send routes to appliance ecvb with community value "191:91".
        7)Create outbound route-map matching source protocol as bgp,prefixes '<redacted-ip>/128','<redacted-ip>/128',
          '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128', community filter "191:91" and set action permit.
        8)Verify the prefixes '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128' are
          present in VR5 with community value "191:91".
        9)Create outbound route-map matching source protocol as bgp,prefixes '<redacted-ip>/128','<redacted-ip>/128',
          '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128', community filter "191:91" and set action deny.
        10)Verify the prefixes '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128' are
          not present in VR5.
        11)Create outbound route-map matching source protocol as bgp,prefixes '<redacted-ip>/128','<redacted-ip>/128',
          '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128', community filter "191:91" with set community
           "200:200,301:201,401:202", MED value "70".
        12)Verify the prefixes '<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128','<redacted-ip>/128' are present
          in VR5 with MED value "70" and community "191:91 200:200,301:201,401:202"

    Test bed: SQA_Auto_VRF6
    BGP session between ECVB lan2 and VR5 g1, ecvb lan1 VR4 g1 default segment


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
        self.exp_prefixes = self.vr4_ipv6_static_rts[::2]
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

    def test_43_bgp_ipv6_outbound_rt_map_local_bgp_prefixes_permit_deny(self):
        self.systemVxoaBgpIPv6()
        self.step.genStep("Create outbound route-map matching local BGP routes with prefixes and permit")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", prefix="|".join(self.exp_prefixes))
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.non_def_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)

        time.sleep(10)
        self.step.genStep("Verify matching local BGP routes prefixes {} redistributed to BGP peer "
                          "VR {} ".format(self.exp_prefixes, self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False)
        self.step.genStep("Configure outbound route-map matching local BGP prefixes with deny and verify routes {}"
                          " are not redistributed to the peer {}".format(self.exp_prefixes, self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", prefix="|".join(self.exp_prefixes), action="deny")
        time.sleep(20)
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False, negative=True)
        
        self.ConfigVR(self.vr_bgp_conf, VR=self.bgp_vr2)
        self.step.genStep("Create outbound route-map matching local BGP routes {} and "
                          "community value {} and set action permit".format(self.vr4_ipv6_static_rts, self.vr_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", comm_flt=self.vr_comm)
        time.sleep(20)
        self.VerifyVrBgpCommunity(self.bgp_vr, self.vr4_ipv6_static_rts, self.vr_comm)
        self.step.genStep("Create outbound route-map matching local BGP routes {} and "
                          "community value {} and set action deny ".format(self.vr4_ipv6_static_rts, self.vr_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", comm_flt=self.vr_comm, action="deny")
        time.sleep(20)
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False, negative=True)
        self.step.genStep("Create outbound route-map matching local BGP routes prefixes {},"
                          "community value {} and set action MED:{}, community:{}".format(self.vr4_ipv6_static_rts,
                                                                                          self.vr_comm, self.bgp_med,
                                                                                          self.bgp_comm))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="bgp", prefix="|".join(self.exp_prefixes), comm_flt=self.vr_comm,
                                     bgp_community=self.bgp_comm, bgp_med=self.bgp_med)
        time.sleep(15)
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_prefixes],
                                                metric=self.bgp_med, admin_distance="20", vr=True)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True)
        self.VerifyVrBgpCommunity(self.bgp_vr, self.exp_prefixes, self.vr_comm+' '+self.bgp_comm.replace(',',' '))

    def tearDown(self):
        try:
            self.ConfigVR(self.del_vr_bgp_conf, VR=self.bgp_vr2)
            self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
