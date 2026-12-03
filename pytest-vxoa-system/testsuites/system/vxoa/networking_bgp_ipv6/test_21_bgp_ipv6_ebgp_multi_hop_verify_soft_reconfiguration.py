import pytest
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_21_bgp_ipv6_ebgp_multi_hop_verify_soft_reconfiguration
]
class Test21BgpIPv6EBgpMultiHopVerifySoftReconfiguration(SystemVxoaBgpIPv6, TestCase):
    """
    Verify  IPv6 BGP behaviour by Soft Reconfiguration [EBGP]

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

    def test_21_bgp_ipv6_ebgp_multi_hop_verify_soft_reconfiguration(self):
        self.systemVxoaBgpIPv6()

        self.step.genStep(
            "Soft Reconfiguration is already set to True, Verify and received-routes command output is having routes on %s." %
            self.sp['name'])

        received_rts_cmd_op = self.ecva_session.execute(
            "sh bgp segment 0 neighbor %s received-routes" % self.peer_ip).split('\n')
        self.step.genInfo("Output of the command 'sh bgp segment 0 neighbor %s received-routes' is %s." % (
        self.peer_ip, received_rts_cmd_op))
        bgp_routes = [v for v in received_rts_cmd_op if re.search('^\d+\:\:\d+', v)]
        routes_on_cmd_line = []
        for route in bgp_routes:
            routes_on_cmd_line.append(route.split()[0])

        assert_true(all(map(lambda x: True if x in routes_on_cmd_line else False, self.exp_sp_bgp_rts)),
                    'Expected BGP routes are missing on the appliance %s on command output of "sh bgp segment 0 neighbor %s received-routes"' % (
                    self.sp['name'], self.peer_ip))

        segment_id = self.get_segment_id(self.default_segment)
        neighbor_rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, self.sp)
        neighbor_rest_data[self.peer_ip]['store_received_routes'] = False
        self.step.genStep(
            "Set Soft Reconfiguration to False and verify received-routes command output is empty on %s and there is no differnce in learned routed and advertized routes to VR and SD-Wan fabric." %
            self.sp['name'])
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, neighbor_rest_data, self.sp)

        time.sleep(60)
        self.verifySpBgpRoutes(self.sp, self.exp_sp_bgp_rts, self.default_segment)
        self.verifyVrBgpRoutes(self.bgp_vr, self.exp_vr_bgp_rts, full_details=False)
        self.verifySpSdwanBgpRoutes(self.sdwan_dst_sp, self.sdwan_src_sp, self.exp_sp_sdwan_bgp_rts,
                                    self.default_segment)
        self.step.genStep("Verify received-routes command output is empty")
        received_rts_cmd_op = self.ecva_session.execute("sh bgp segment 0 neighbor %s received-routes" % self.peer_ip)
        self.step.genInfo("Output of the command 'sh bgp segment 0 neighbor %s received-routes' is %s." % (
        self.peer_ip, received_rts_cmd_op))
        assert_true(received_rts_cmd_op.endswith("Received routes:"), "received-routes command output is not empty")

        bgp_routes = [v for v in received_rts_cmd_op.split('\n') if re.search('^\d+\:\:\d+', v)]
        routes_on_cmd_line = []
        for route in bgp_routes:
            routes_on_cmd_line.append(route.split()[0])
        assert_equal(len(routes_on_cmd_line), 0)
