import pytest
import time

from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_23_bgp_ipv6_ebgp_multi_hop_admin_status_down
]
class Test23BgpIPv6EBgpMultiHopAdminStatusDown(SystemVxoaBgpIPv6, TestCase):
    """
    Bring up IPv6 BGP over multi hop Peer Adjacency [EBGP].
    Modify BGP Admin Status to down . Check if IPv6 BGP session go down  and Advertised routes are withdrawn .
    Modify BGP Admin Status to Up . Check if IPv6 BGP session go Up  and Routes are Advertised correctly  .

    Test bed: SQA_Auto_VRF6
    BGP session between ECVA wan2 and VR3 g1, default segment

    Category/group: Routing
    Feature: BGP IPv6
    author: npadala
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

    def test_23_bgp_ipv6_ebgp_multi_hop_admin_status_down(self):
        self.systemVxoaBgpIPv6()

        segment_id = self.get_segment_id(self.default_segment)
        neighbor_rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, self.sp)
        neighbor_rest_data[self.peer_ip]['enable'] = False
        self.step.genStep("Modify BGP admin status to Down and verify BGP routes are withdrawn in %s, %s and on SD-Wan fabric on %s" % (self.sp, self.vrs[0]['name'], self.sdwan_dst_sp))
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, neighbor_rest_data, self.sp)

        assert_true(self.isBgpPeersStateAdminDown(self.sp, self.exp_sp_bgp_peers, self.default_segment))
        time.sleep(60)

        sp_bgp_routes = self.getSpBgpRoutes(self.sp, self.default_segment, full_details=False)
        non_exp_routes = self.exp_sp_bgp_rts
        self.step.genInfo('Non expected BGP routes on the appliance "%s" are: %s, actual BGP rotes are: %s' % (self.sp['name'], non_exp_routes, sp_bgp_routes))
        assert_true(all(map(lambda x: True if x not in sp_bgp_routes else False, non_exp_routes)),
                    'non expected BGP routes are present on the appliance %s.' % self.sp['name'])

        vr_bgp_routes = self.getVrBgpRoutes(self.vrs[0], full_details=False)
        non_exp_routes = self.exp_vr_bgp_rts
        self.step.genInfo('Non Expected BGP routes on the VR "%s" are: %s, actual BGP rotes are: %s' % (self.vrs[0]['name'], non_exp_routes, vr_bgp_routes))
        assert_true(all(map(lambda x: True if x not in vr_bgp_routes else False, non_exp_routes)),
                    'non expected BGP routes are present on the VR %s.' % self.vrs[0]['name'])

        sdwan_bgp_routes = self.getSpSdwanRoutes(self.sdwan_dst_sp, self.sdwan_src_sp['name'], self.default_segment, full_details=False)
        non_exp_routes = self.exp_sp_sdwan_bgp_rts
        self.step.genInfo(
            'Non expected BGP SD-wan routes on the appliance "%s" are: %s, all the actual SD-WAN routes (BGP and other SD-wan routes) are: %s' % (
            self.sdwan_dst_sp['name'], non_exp_routes, sdwan_bgp_routes))
        assert_true(all(map(lambda x: True if x not in sdwan_bgp_routes else False, non_exp_routes)),
                    'Non expected BGP Sdwan routes are present on the appliance %s.' % self.sdwan_dst_sp['name'])

        neighbor_rest_data[self.peer_ip]['enable'] = True
        self.step.genStep(
            "Modify BGP admin status to Up and verify BGP routes are learned in %s, and Advertised correctly to %s and to SD-Wan fabric on %s" % (
            self.sp, self.vrs[0]['name'], self.sdwan_dst_sp))
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, neighbor_rest_data, self.sp)

        assert_true(self.isBgpPeersStateEstablished(self.sp, self.exp_sp_bgp_peers, self.default_segment))
        time.sleep(60)
        self.verifySpBgpRoutes(self.sp, self.exp_sp_bgp_rts, self.default_segment)
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_vr_bgp_rts, full_details=False)
        self.verifySpSdwanBgpRoutes(self.sdwan_dst_sp, self.sdwan_src_sp, self.exp_sp_sdwan_bgp_rts,
                                    self.default_segment)


