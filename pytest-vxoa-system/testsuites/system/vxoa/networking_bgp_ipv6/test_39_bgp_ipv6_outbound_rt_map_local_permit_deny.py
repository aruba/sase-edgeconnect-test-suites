import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_39_bgp_ipv6_outbound_rt_map_local_permit_deny
]
class test_39_bgp_ipv6_outbound_rt_map_local_permit_deny(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify outbound route map matching local

     Steps:
        1)Enable eBGP bw the appliance ecvb(asn 100) and vr5(asn 200) Using systemVxoaBgpIPv6().
        2)Create outbound route-map matching local static/connected with permit.
        3)Verify local/static routes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" are redistributed to VR5.
        4)Create outbound route-map matching local static/connected with deny.
        5)Verify local/static routes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128" are not redistributed to VR5.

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
        self.exp_prefixes = self.ecvb_default_seg_ipv6_static_rts
        self.cnctd_prefixes = re.sub(r'\:(\S+)\/', ('::/'), self.drive_data['ecvb_wan2_ipv6'][0]),\
                              re.sub(r'\:(\S+)\/', ('::/'), self.drive_data['ecvb_lan1.10_ipv6'][0])
        self.exp_prefixes = self.exp_prefixes + list(self.cnctd_prefixes)
        self.non_def_rtmap_outbound = "test_outbound_rtmap_tc39"

    def test_39_bgp_ipv6_outbound_rt_map_local_permit_deny(self):
        self.systemVxoaBgpIPv6()
        self.step.genStep("Create outbound route-map matching local(static/connected) routes")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="local")
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.non_def_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        # exp_data = self.expected_bgp_attributes(self.exp_prefixes, peer_ip=self.peer_ip,
        #                                         local_inf=self.peer_local_interface, community=self.vr_community)
        time.sleep(60)
        self.step.genStep("Verify prefixes {} redistributed to VR {}".format(self.exp_prefixes, self.bgp_vr['name']))
        # self.verifySpBgpRoutes(self.sp, exp_data, self.default_segment, True)
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False, connected=True)
        self.step.genStep("Modify outbound route-map matching SDWAN local/static routes with action deny")
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="local", action="deny")
        time.sleep(30)
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_prefixes, full_details=False, negative=True)

    def tearDown(self):
        try:
            # self.ConfigVR(self.del_vr_bgp_conf, VR=self.bgp_vr)
            self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
