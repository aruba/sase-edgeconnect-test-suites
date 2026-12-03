import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_50_verify_le_and_ge_prefix_match_for_bgp_inbound_rt_map
]
class test_50_verify_le_and_ge_prefix_match_for_bgp_inbound_rt_map(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP bw ECVB lan2 and VR5 g1. default segment

    Steps:
        1)Enable eBGP bw the appliance ecvb(asn 100),vr5(asn 200) Using systemVxoaBgpIPv6().
        2)Configure static routes <redacted-ip>/51,<redacted-ip>/52,<redacted-ip>/53,<redacted-ip>/54,<redacted-ip>/55,<redacted-ip>/56 in VR5.
        3)Configure inbound route-map matching prefixes '<redacted-ip>/51 le 54' in appliance ecvb.
        4)Verify prefixes '<redacted-ip>/51', '<redacted-ip>/52', '<redacted-ip>/53', '<redacted-ip>/54' are installed in appliance ecvb.
        5)Verify prefixes '<redacted-ip>/55', '<redacted-ip>/56'are not installed in appliance ecvb.
        6)Configure inbound route-map matching prefixes '<redacted-ip>/51 ge 53' in appliance ecvb.
        7)Verify prefixes '<redacted-ip>/53', '<redacted-ip>/54', '<redacted-ip>/55', '<redacted-ip>/56' are installed in appliance ecvb.
        8)Verify prefixes'<redacted-ip>/51', '<redacted-ip>/52' are not installed in appliance ecvb.
        9)Configure inbound route-map matching prefixes '<redacted-ip>/51 ge 52 le 55' in appliance ecvb.
        10)Verify prefixes '<redacted-ip>/52', '<redacted-ip>/53', '<redacted-ip>/54', '<redacted-ip>/55' are installed in appliance ecvb.
        11)Verify prefixes '<redacted-ip>/51', '<redacted-ip>/56' are not installed in appliance ecvb.

    Test bed: SQA_Auto_VRF6

    Category/group: Routemap Enhancement IPv6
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
        self.exp_prefixes = self.vr5_ipv6_other_nw
        self.rtmap_name = "tc50_inbound_rtmap"

    def test_50_verify_le_and_ge_prefix_match_for_bgp_inbound_rt_map(self):
        self.systemVxoaBgpIPv6()
        self.confIPv6StaticRtsInVr(self.bgp_vr, [{'route': x, 'nh': 'Null0'} for x in self.vr5_ipv6_other_nw])
        self.step.genStep("Create BGP inbound route-map matching prefixes {} le"
                          " ".format(self.exp_prefixes[0]+' le 54'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, prefix=self.exp_prefixes[0]+' le 54')
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.rtmap_name,
                            rtmap_outbound=self.peer_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        time.sleep(20)
        self.step.genStep("Verify routes: {} are present in the appliance".format(self.vr5_ipv6_other_nw[:4]))
        self.verifySpBgpRoutes(self.sp, self.vr5_ipv6_other_nw[:4], self.default_segment, full_details=False)
        self.step.genStep("Verify routes: {} are not present in the appliance".format(self.vr5_ipv6_other_nw[4:]))
        self.verifySpBgpRoutes(self.sp, self.vr5_ipv6_other_nw[4:], self.default_segment, full_details=False,
                               negative=True)
        self.step.genStep("Create BGP inbound route-map matching prefixes {} ge".format(self.exp_prefixes[0]+' ge 53'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name, prefix=self.exp_prefixes[0] + ' ge 53')
        time.sleep(20)
        self.step.genStep("Verify routes: {} are present in the appliance".format(self.vr5_ipv6_other_nw[2:]))
        self.verifySpBgpRoutes(self.sp, self.vr5_ipv6_other_nw[2:], self.default_segment, full_details=False)
        self.step.genStep("Verify routes: {} are not present in the appliance".format(self.vr5_ipv6_other_nw[:2]))
        self.verifySpBgpRoutes(self.sp, self.vr5_ipv6_other_nw[:2], self.default_segment, full_details=False,
                               negative=True)
        self.step.genStep(
            "Create BGP inbound route-map matching prefixes {} le & ge".format(self.exp_prefixes[0] + ' ge 52 le 55'))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.rtmap_name,
                                     prefix=self.exp_prefixes[0] + ' ge 52 le 55')
        time.sleep(20)
        self.step.genStep("Verify routes: {} are present in the "
                          "appliance".format(self.vr5_ipv6_other_nw[1:5]))
        self.verifySpBgpRoutes(self.sp, self.vr5_ipv6_other_nw[1:5], self.default_segment, full_details=False)
        self.step.genStep("Verify routes: {} are not present in the appliance".format(self.vr5_ipv6_other_nw[::5]))
        self.verifySpBgpRoutes(self.sp, self.vr5_ipv6_other_nw[::5], self.default_segment, full_details=False,
                               negative=True)

    def tearDown(self):
        try:
            self.confIPv6StaticRtsInVr(self.bgp_vr, [{'route': x, 'nh': 'Null0'} for x in self.vr5_ipv6_other_nw],
                                       remove=True)
            self.config_bgp_route_map_sp(self.sp_id, type="inbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
