import lab_credentials
import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import time
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_41_bgp_ipv6_ibgp_outbound_rt_map_local_prefixes
]
class test_41_bgp_ipv6_ibgp_outbound_rt_map_local_prefixes(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 iBGP and verify outbound route map matching local prefixes.

     Steps:
        1)Enable iBGP bw the appliance ecvb(asn 100) and vr5(asn 100) Using systemVxoaBgpIPv6().
        2)Create outbound route-map matching source protocol as local, prefixes '<redacted-ip>,<redacted-ip>,<redacted-ip>,
          <redacted-ip>,<redacted-ip>,<redacted-ip>' and set local preference as "150".
        3)Verify the prefixes '<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>' has local prefernce value "150"
        4)Modify the local-preference value to 120 in outbound route-map and verify prefixes
          '<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>' local-preference value changed to "120" in VR5.
        5)Create outbound route-map matching source protocol as local, prefixes '<redacted-ip>,<redacted-ip>,<redacted-ip>,
          <redacted-ip>,<redacted-ip>,<redacted-ip>' and set MED value as 77.
        6)Verify the prefixes '<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>' has MED value as 77 in VR5.
        7)Modify the MED value to 79 in outbound route-map and verify prefixes '<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,
          <redacted-ip>' MED value changed to 79 in VR5.
        8)Create outbound route-map matching source protocol as local, prefixes '<redacted-ip>,<redacted-ip>,<redacted-ip>,
          <redacted-ip>,<redacted-ip>,<redacted-ip>' and set nhop as "<redacted-ip>".
        9)Verify the prefixes '<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>' has nhop value as "<redacted-ip>" in VR5.
        10)Modify the nhop value to "<redacted-ip>" in outbound route-map and verify prefixces
          '<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>' nhop value is changed to "<redacted-ip>" in VR5.

    Test bed: SQA_Auto_VRF6
    iBGP session between ECVB lan2 and VR5 g1, default segment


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
        self.peer_keep_alive_timer = 30
        self.peer_hold_timer = 90
        self.peer_md5_pwd = ''
        self.exp_sp_bgp_peers = [self.drive_data['vr5_g1_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr5_ipv6_static_rts
        self.bgp_vr = self.vrs[0]
        self.vr_bgp_neighbor = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
        self.vr_asn = 100
        self.vr_remote_as = 100
        self.exp_vr_bgp_rts = self.ecva_default_seg_ipv6_static_rts
        self.BGPCli = BGPCli(self.sps, [self.ecva_session, self.ecvb_session])
        self.cnctd_prefixes = re.sub(r'\:(\S+)\/', ('::/'), self.drive_data['ecvb_wan2_ipv6'][0]),\
                              re.sub(r'\:(\S+)\/', ('::/'), self.drive_data['ecvb_lan1.10_ipv6'][0])
        self.prefixes = self.ecvb_default_seg_ipv6_static_rts + list(self.cnctd_prefixes)
        self.exp_prefixes = self.prefixes[::2]
        self.local_pref = "150"
        self.bgp_med = "77"
        self.lcl_pref = "135"
        self.non_def_rtmap_outbound = "test_outbound_rtmap_tc41"
        self.bgp_nhop, self.new_bgp_nhop = (lab_credentials.get('ip6_0791')), (lab_credentials.get('ip6_0793'))

    def test_41_bgp_ipv6_ibgp_outbound_rt_map_local_prefixes(self):
        self.systemVxoaBgpIPv6()
        self.step.genStep("Create outbound route-map matching local(static/connected) routes and prefixes {}"
                          "with set local preference {}".format(self.exp_prefixes, self.local_pref))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="local", local_pref=self.local_pref, prefix="|".join(self.exp_prefixes))
        self.addBgpPeerOnSP(self.sp, segment=self.default_segment, peer_ip=self.peer_ip,
                            directly_connected=self.peer_directly_connected, local_interface=self.peer_local_interface,
                            peer_asn=self.peer_asn, as_override=self.peer_as_override, peer_type=self.peer_type,
                            enable=self.peer_enable, soft_reconfig=self.peer_soft_reconfig,
                            next_hop_self=self.peer_next_hop_self, rtmap_inbound=self.peer_rtmap_inbound,
                            rtmap_outbound=self.non_def_rtmap_outbound, bfd_desired=self.peer_bfd_desired,
                            keep_alive_timer=self.peer_keep_alive_timer, hold_timer=self.peer_hold_timer,
                            md5_passwd=self.peer_md5_pwd, gms_marked=self.peer_gms_marked)

        time.sleep(30)
        self.step.genStep("Verify matching local prefixes {}  redistributed to iBGP peer "
                          "VR {} with local preference {}".format([prefix.split('/')[0] for prefix in
                                                                   self.exp_prefixes], self.bgp_vr['name'],
                                                                  self.local_pref))
        self.VerifyVrBgpLocalPreference(self.bgp_vr, self.exp_prefixes, self.local_pref)
        self.step.genStep("Modify the local preference value to {} in outbound route-map and verify it is applied "
                          "to the prefixes immediately in VR {}".format("120", self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="local", local_pref="120", prefix="|".join(self.exp_prefixes))
        time.sleep(5)
        self.VerifyVrBgpLocalPreference(self.bgp_vr, self.exp_prefixes, "120")
        self.step.genStep("Create outbound route-map matching local(static/connected) routes and prefixes {}"
                          "with set MED {}".format(self.exp_prefixes, self.bgp_med))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="local", bgp_med=self.bgp_med, prefix="|".join(self.exp_prefixes))
        self.step.genStep("Verify matching local prefixes {}  redistributed to "
                          "VR {} with med {}".format([prefix.split('/')[0] for prefix in self.exp_prefixes],
                                                     self.bgp_vr['name'], self.bgp_med))
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_prefixes],
                                                metric=self.bgp_med, admin_distance="200", vr=True)
        time.sleep(20)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True, connected=True)
        self.step.genStep("Modify the med value to {}  in outbound route-map and verify it is applied to the"
                          " prefixes immediately in VR {}".format("79", self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="local", bgp_med="79", prefix="|".join(self.exp_prefixes))
        time.sleep(20)
        exp_data = self.expected_bgp_attributes([prefix.split('/')[0] for prefix in self.exp_prefixes],
                                                metric="79", admin_distance="200", vr=True)
        self.verifyVrBgpRoutes(self.bgp_vr, exp_data, full_details=True, connected=True)
        self.step.genStep("Create outbound route-map matching local prefixes {} and "
                          "set next-hop value as {} ".format(self.exp_prefixes, self.bgp_nhop))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="local", next_hop=self.bgp_nhop,
                                     prefix="|".join(self.exp_prefixes))
        time.sleep(20)
        self.VerifyVrBgpNexthop(self.bgp_vr, self.exp_prefixes, self.bgp_nhop)
        self.step.genStep("Modify the nhop value to {}  in outbound route-map and verify it is applied to the"
                          " prefixes immediately in VR {}".format(self.new_bgp_nhop, self.bgp_vr['name']))
        self.config_bgp_route_map_sp(self.sp_id, rtmap_name=self.non_def_rtmap_outbound, type="outbound",
                                     src_proto="local", next_hop=self.new_bgp_nhop,
                                     prefix="|".join(self.exp_prefixes))
        time.sleep(20)
        self.VerifyVrBgpNexthop(self.bgp_vr, self.exp_prefixes, self.new_bgp_nhop)

    def tearDown(self):
        try:
            self.config_bgp_route_map_sp(self.sp_id, type="outbound", delete=True)
            self.disableBgp(self.sp, self.default_segment)
            list(map(lambda x: x.close(), self.allspsessions))
            self.configIPv6BgpOnVR(vr=self.bgp_vr, remove=True)
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
