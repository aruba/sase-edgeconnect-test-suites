import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_30_bgp_ipv6_ebgp_multi_hop_bfd_enabled
]
class test_30_bgp_ipv6_ebgp_multi_hop_bfd_enabled(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP over multi hop Peer Adjacency [EBGP] with BFD enabled

    Test bed: SQA_Auto_VRF6
    BGP session between ECVA wan2 and VR3 g1, default segment
    Steps:
        1)Configure loopback addresses <redacted-ip>/128 in appliance ecva and <redacted-ip>/128 in VR3
        2)Configure static routes on ecva, VR3 and the transit VR2.
        3)Configure eBGP between the appliance ecva(asn 100) and VR3(asn 200) & multi-hop enabled.
        4)Enable BFD globally on the appliance ecva and enable BFD on the bgp peer config.
        5)Configure BFD on the VR3.
        6)Clear the BGP session from the VR5 using clear ip bgp *.
        7)Verify BGP neighbor status on the appliance ecva with BFD enabled.

    Category/group: Routing
    Feature: BGP IPv6
    author: sselvarajan
    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][2]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecva
        self.segment = self.default_segment
        self.sp_asn = 100
        self.peer_ip = self.drive_data['vr3_g1_ipv6'][0].split("/")[0]
        self.peer_local_interface = 'wan2'
        self.peer_asn = 200
        self.peer_directly_connected = False    # Multi hop
        self.peer_keep_alive_timer = 30
        self.peer_hold_timer = 90
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr3_g1_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr3_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecva_wan2_ipv6'][0].split("/")[0]
        self.vr_asn = 200
        self.vr_remote_as = 100
        self.multi_hop = True
        self.max_hop_cnt = 2
        self.exp_vr_bgp_rts = self.ecvb_default_seg_ipv6_static_rts
        self.sp = self.sdwan_src_sp = self.ecva
        self.sdwan_dst_sp = self.ecvb
        self.vr_bfd = True

    def test_30_bgp_ipv6_ebgp_multi_hop_bfd_enabled(self):
        self.systemVxoaBgpIPv6()
        self.step.genStep("Enable BFD globally in the appliance {}".format(self.sp['name']))
        self.enable_bfd_globally(self.sp)
        self.step.genStep("Enable BFD in VR {}".format(self.bgp_vr['name']))
        if self.vr_bfd:
            self.bgp_vr['vr_sess'].execute("config t")
            self.bgp_vr['vr_sess'].execute(
                "bfd map ipv6 {} {} tc30_bgp_ipv6".format(self.vr_bgp_neighbor+"/128", self.peer_ip+"/128"))
            self.bgp_vr['vr_sess'].execute("bfd-template multi-hop tc30_bgp_ipv6")
            self.bgp_vr['vr_sess'].execute("interval min-tx 300 min-rx 300 multiplier 3")
            self.bgp_vr['vr_sess'].execute("exit")
            self.bgp_vr['vr_sess'].execute("exit")
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.peer_rtmap_outbound, bfd_desired=True,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)
        vr_bfd_conf = ["router bgp {}".format(self.vr_asn), "neighbor {} fall-over bfd multi-hop".format(self.vr_bgp_neighbor),
                       "exit", "exit"]
        self.ConfigVR(vr_bfd_conf, self.bgp_vr)
        self.bgp_vr['vr_sess'].execute("clear ip bgp *")
        time.sleep(180)
        self.step.genInfo("Verify BGP state after enabling BFD")
        assert_true(self.isBgpPeersStateEstablished(self.sp, self.exp_sp_bgp_peers, self.default_segment,
                                                    time_out=360))

    def tearDown(self):
        try:
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.enable_bfd_globally(self.sp, enable=False)
            self.step.genInfo("Disabling BFD in VR {}".format(self.bgp_vr['name']))
            self.bgp_vr['vr_sess'].execute("config t")
            self.bgp_vr['vr_sess'].execute("no bfd map ipv6 {} {} tc30_bgp_ipv6".format(self.vr_bgp_neighbor+"/128",
                                                                                        self.peer_ip+"/128"))
            self.bgp_vr['vr_sess'].execute("no bfd-template multi-hop tc30_bgp_ipv6")
            self.bgp_vr['vr_sess'].execute("exit")
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
