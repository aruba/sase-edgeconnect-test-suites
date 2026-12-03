import pytest
import time

from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_19_bgp_ipv6_ebgp_single_hop_verify_override_asn
]
class Test19BgpIPv6EBgpSingleHopVerifyOverrideAsn(SystemVxoaBgpIPv6, TestCase):
    """
    Verify Override ASN on IPv6 BGP over Single hop Peer Adjacency [EBGP]

    Test bed: SQA_Auto_VRF6
    BGP session between ECVB  (ASN 100) and VR5 (ASN 200), default segment
    BGP session between ECVB  (ASN 100) and VR7 (ASN 200), default segment

    Initially ASN Override is disabled the VR5 Peer and it will not install VR7 routes in VR5 bgp routes table as both
    the VRs having same as num 200. As path of VR7 routes will be 100, 200 and whenever VR5 sees it's own as number
    it won't install those routes.

    Then enable ASN Override, VR5 receives VR7 routes with as path 100, 100 and as there is no 200 in those routes
    it will install into it's BGP routing table.

    Category/group: Routing
    Feature: BGP IPv6
    author: npadala
    """

    def init(self):
        self.vr_names = [self.drive_data['vrs'][4], self.drive_data['vrs'][6]]
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.sp = self.ecvb
        self.segment = self.default_segment
        self.sp_asn = 100
        self.peer1_ip = self.drive_data['vr5_g1_ipv6'][0].split("/")[0]
        self.peer1_local_interface = 'lan2'
        self.peer1_asn = 200
        self.peer2_ip = self.drive_data['vr7_g1_ipv6'][0].split("/")[0]
        self.peer2_local_interface = 'wan2'
        self.peer2_asn = 200
        self.peer_as_override = False
        self.exp_sp_bgp_peers = [self.drive_data['vr5_g1_ipv6'][0].split("/")[0], self.drive_data['vr7_g1_ipv6'][0].split("/")[0]]
        self.exp_sp_bgp_rts = self.exp_sp_sdwan_bgp_rts = self.vr5_ipv6_static_rts + self.vr7_ipv6_static_rts
        self.bgp_vr5 = self.vrs[0]
        self.bgp_vr7 = self.vrs[1]
        self.vr5_bgp_neighbor = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
        self.vr5_asn = 200
        self.vr5_remote_as = 100
        self.vr7_bgp_neighbor = self.drive_data['ecvb_wan2_ipv6'][0].split("/")[0]
        self.vr7_asn = 200
        self.vr7_remote_as = 100

    def test_19_bgp_ipv6_ebgp_single_hop_verify_override_asn(self):
        self.configBgpOnSp(self.sp, segment=self.default_segment, asn=self.sp_asn, rtr_id=self.sp_rtr_id,
                           graceful_restart=self.graceful_restart, max_restart_time=self.max_restart_time,
                           stale_path_time=self.stale_path_time, as_path_propagate=self.as_path_propagate,
                           log_bgp_update_msgs=self.log_bgp_update_msgs, enable_gms_marked=self.enable_gms_marked)
        self.addBgpPeerOnSP(self.sp, peer_ip=self.peer1_ip, local_interface=self.peer1_local_interface,
                            peer_asn=self.peer1_asn, as_override=self.peer_as_override)
        self.addBgpPeerOnSP(self.sp, peer_ip=self.peer2_ip, local_interface=self.peer2_local_interface,
                            peer_asn=self.peer2_asn, as_override=self.peer_as_override, )
        self.configIPv6BgpOnVR(self.bgp_vr5, self.vr5_bgp_neighbor,
                               vr_asn=self.vr5_asn, remote_as=self.vr5_remote_as)
        self.configIPv6BgpOnVR(self.bgp_vr7, self.vr7_bgp_neighbor,
                               vr_asn=self.vr7_asn, remote_as=self.vr7_remote_as)

        assert_true(self.isBgpPeersStateEstablished(self.sp, self.exp_sp_bgp_peers, self.default_segment))
        time.sleep(60)
        self.verifySpBgpRoutes(self.sp, self.exp_sp_bgp_rts, self.default_segment)
        self.verifyVrBgpRoutes(self.bgp_vr5, self.ecvb_default_seg_ipv6_static_rts, full_details=False)
        self.verifyVrBgpRoutes(self.bgp_vr7, self.ecvb_default_seg_ipv6_static_rts, full_details=False)
        self.verifySpSdwanBgpRoutes(self.sdwan_dst_sp, self.sdwan_src_sp, self.exp_sp_sdwan_bgp_rts,
                                    self.default_segment)
        self.step.genStep("Verify %s routes %s not installed into BGP routes table of %s as both the VRs having same as number %s "
                  "and asn override is disabled." %(self.bgp_vr7['name'], self.vr7_ipv6_static_rts,
                                                    self.bgp_vr5['name'], self.peer1_asn))
        vr5_bgp_routes = self.getVrBgpRoutes(self.vrs[0], full_details=False)
        non_exp_routes = self.vr7_ipv6_static_rts
        self.step.genInfo('Non Expected BGP routes on the VR "%s" are: %s, actual BGP rotes are: %s' % (
            self.vrs[0]['name'], non_exp_routes, vr5_bgp_routes))
        assert_true(all(map(lambda x: True if x not in vr5_bgp_routes else False, non_exp_routes)),
                    'non expected BGP routes are present on the VR %s.' % self.vrs[0]['name'])

        segment_id = self.get_segment_id(self.default_segment)
        neighbor_rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, self.sp)
        neighbor_rest_data[self.peer1_ip]['as_override'] = True
        self.step.genStep(
            "Enable Override ASN for the peers %s on the appliance %s " % (
            self.exp_sp_bgp_peers[0], self.ecvb['name']))
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, neighbor_rest_data, self.sp)
        time.sleep(60)

        self.step.genStep(
            "Verify %s routes %s are installed into BGP routes table of %s as both the VRs having same as number %s "
            "but asn override is enabled." % (self.bgp_vr7['name'], self.vr7_ipv6_static_rts,
                                              self.bgp_vr5['name'], self.peer1_asn))
        self.verifyVrBgpRoutes(self.bgp_vr5, self.ecvb_default_seg_ipv6_static_rts + self.vr7_ipv6_static_rts, full_details=False)



