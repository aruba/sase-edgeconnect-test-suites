import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
# from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w_ext,
    pytest.mark.test_tc12_l2w_ext_sub_config_ecva_spoke
]
class TestTc12L2WExtSubConfEcvaSpoke(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68973: Add trust zone to lan interface and untrust zone to BIO. Make sure the subnet is not an internal subnet.
    Configure backhaul via overlay option as preferred policy. Route lookup does not point to peer.
    Configure appliance as spoke. Verify that the packets are dropped at spoke
    Testplan tc no: 12
    Test steps:
    1. Add trust zone to lan0 interface and untrust zone to BIO.
    2. Create and apply BIO to ecva1 and ecvb with HUB(ecvb)
    3. Enable subnet sharing
    5. Add static default route point to vrrp interface on tga1
    6. Add security policy to permit trust to untrust zone traffic to complete the return flow on ecva1.
    7. Add security policy to permit untrust to default zone traffic to allow out of internet intf on ecvb
    8. Verify the ping traffic from tga1 to <redacted-ip> should be drop at the spoke
    9. Abort traffic and reset the flows
    10. Deny security policy from trust to untrust zone traffic to drop at source.
    11. Verify the ping traffic from tga1 to <redacted-ip> should be denied at source
    12. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w_ext
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  #lan0
        self.zones = [self.trust_zone]

    def test_tc12_l2w_ext_sub_config_ecva_spoke(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=[self.zones[0]])
        self.step.genStep("Create a BIO and Apply with spoke")
        data = {
            "name": self.BIO1,
            "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []},
            'zoneId': self.untrust_zone_id,
            'overlayFallbackOption': '1',
            'match': {
                "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
            "wanPorts": {"primary": [self.MPLS1, self.INET1], "backup": [], "multiCrossConnect": {}, "secondary": []},
            "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                               "localBreakout": {"primary": [], "backup": []}}
        }
        self.createBIO(BIOdetail=data)
        self.applyOverlayWithHub(sps=[self.sp1, self.sp3], bio=self.BIO1, hub_nepk=self.nepk3)
        self.enableSubnetSharing_vrf(self.sps)
        self.tgs[0]['tgsess'].execute("ip route add default via {} dev eth1".format(self.tb_params['VRRP_AB-IP']))

        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'Policy Drop'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'None'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'Policy Drop'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Reason', 'value': 'Drop action hit in Preferred Policy Order'}]
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def after(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.removeBIO()
        self.deleteSecurityPolicyMap(self.sp1)
        self.deleteSecurityPolicyMap(self.sp3)
        self.tgs[0]['tgsess'].execute("ip route del default via {} dev eth1".format(self.tb_params['VRRP_AB-IP']))
        list(map(lambda id: postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % id,
                                               {"id": id, "networkRole": 0}), self.nepks))
