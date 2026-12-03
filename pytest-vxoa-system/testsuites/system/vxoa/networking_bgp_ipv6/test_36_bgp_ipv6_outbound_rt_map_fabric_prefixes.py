import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_36_bgp_ipv6_outbound_rt_map_fabric_prefixes
]
class test_36_bgp_ipv6_outbound_rt_map_fabric_prefixes(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP and verify outbound route map matching sdwan-fabric prefixes.

    Steps:
        1)Enable eBGP bw the appliance ecvb(asn 100) and vr5(asn 200) Using systemVxoaBgpIPv6().
        2)Create outbound route-map matching "SDWAN-FABRIC" and prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128".
        3)Verify only the matching prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128, <redacted-ip>/128,<redacted-ip>/128"
          are present in VR5.
        4)Create outbound route-map matching "SDWAN-FABRIC" and prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128,
          <redacted-ip>/128,<redacted-ip>/128" with deny.
        5)Verify only the matching prefixes "<redacted-ip>/128,<redacted-ip>/128,<redacted-ip>/128, <redacted-ip>/128,<redacted-ip>/128"
          are not present in VR5.
        6)Add new static route <redacted-ip>/128 in the remote appliance ecva and verify the newly added route is
          not present in the VR5.
        7)Modify the outbound routemap by setting action "permit" from deny.
        8)Verify the newly added static route is present in VR5.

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
        self.non_def_rtmap_outbound = "test_outbound_rtmap_tc36"
        self.new_static_rt = (lab_credentials.get('ip6_0039') + '/128')
        self.metric= "50"

    def test_36_bgp_ipv6_outbound_rt_map_fabric_prefixes(self):
        self.systemVxoaBgpIPv6()
        self.step.genStep("Create outbound route-map matching sdwan_fabric prefixes {} and "
                          "set local preference".format(self.exp_prefixes))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare",  prefix="|".join(self.exp_prefixes))
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.non_def_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(60)
        self.step.genStep("Verify matching fabric prefixes {}  redistributed to "
                          "VR {}".format([prefix.split('/')[0] for prefix in self.exp_prefixes], self.bgp_vr['name']))
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_prefixes],
                                                metric=self.metric, vr=True)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True)
        self.step.genStep("Modify outbound route-map matching sdwan_fabric prefixes {} with "
                          "action deny".format(self.exp_prefixes))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", action="deny", prefix="|".join(self.exp_prefixes))
        time.sleep(60)
        self.step.genStep("Verify matching fabric prefixes {} are not redistributed to VR"
                          " {}".format(self.exp_prefixes, self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_vr_bgp_rts, full_details=False, negative=True)
        self.step.genStep("Add new IPv6 static route in the remote appliance {}".format(self.sps[0]['name']))
        self.addIPv6StaticRoutesOnSp(self.ecva, prefixes=[self.new_static_rt])
        time.sleep(30)
        self.step.genStep("Verify the newly added static route {} is not redistributed to VR "
                          "{}".format(self.new_static_rt, self.bgp_vr['name']))
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_vr_bgp_rts, full_details=False, negative=True)
        self.step.genStep("Modify outbound route-map matching newly added sdwan_fabric prefix {} with action"
                          " permit".format(self.new_static_rt))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="subshare", action="permit", prefix=self.new_static_rt)
        time.sleep(30)
        exp_data1 = self.expected_bgp_attributes([self.new_static_rt.split('/')[0]],
                                                 metric=self.metric, vr=True)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data1, full_details=True)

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
