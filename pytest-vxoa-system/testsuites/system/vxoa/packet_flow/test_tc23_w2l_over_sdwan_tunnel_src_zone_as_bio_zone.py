import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
# from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_w2l,
    pytest.mark.test_tc23_w2l_over_sdwan_tunnel_src_zone_as_bio_zone
]
class TestTc23W2LTrafficOverSdwanTunSrcZoneAsBioZone(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68979: Send the packet through SD-WAN tunnel. Source zone is identified from BIO zone. Make sure route lookup points the route on LAN side.
    If BIO to lan zone is permitted send the packet through lan interface. Else drop the packet.
    Testplan tc no: 24
    Test steps:
    1. Add trust zone to lan0 interface and untrust zone to BIO.
    2. Update default firewall mode for all interface on ecva1
    3. configure vrrp between ecva1 and ecva2
    4. Create BIO with local breakout as pref policy and apply BIO to all appliances
    5. Add security policy to permit from trust to untrust zone traffic
    8. Add security policy to permit from untrust to default zone traffic
    9. Verify the ping traffic from tga1 to tgb1-wan0 intf, it should be successful
    10. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_w2l
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  # lan0
        self.all_interfaces_sp1 = [self.dep_interfaces[3], self.dep_interfaces[5], self.dep_interfaces[0],
                                   self.dep_interfaces[1]]
        self.zones = [self.trust_zone]
        self.ecva1_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[1]]

    def test_tc23_w2l_over_sdwan_tunnel_src_zone_as_bio_zone(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=[self.zones[0]])
        self.update_deployment_profile(sp=self.sp1, all_update=False, fwmode_update=True,
                                       interfaces=self.all_interfaces_sp1, fwmodes=self.ecva1_fwmodes)
        self.configVRRPByRest(sps=self.HA_appliances, exp_cfg=self.vrrp_cfg)
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": [self.MPLS1], "backup": []},
                     'boostTraffic': True,
                     'zoneId': self.untrust_zone_id,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                        "localBreakout": {"primary": [self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail)
        self.applyBIO()
        self.addSecurityPolicy(self.sp1, src_zone=self.trust_zone, dst_zone=self.untrust_zone, action="allow", priority='10')
        self.addSecurityPolicy(self.sp3, src_zone=self.untrust_zone, dst_zone='Default', action="allow", priority='10')

        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        src_zone = "{} ({})".format(self.trust_zone, self.trust_zone_id)
        dst_zone = "{} ({})".format(self.untrust_zone, self.untrust_zone_id)
        map_name = "{} to {} ({}_{})".format(self.trust_zone, self.untrust_zone, self.trust_zone_id, self.untrust_zone_id)
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ol_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'}]
        src_zone = "{} ({})".format(self.untrust_zone, self.untrust_zone_id)
        dst_zone = "Default (0)"
        map_name = "{} to Default ({}_0)".format(self.untrust_zone, self.untrust_zone_id)
        expected_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.Catchall)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'}]
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.flow_dst_ip1, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp3, port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp2))

    def after(self):
        self.deleteSecurityPolicyMap(self.sp1)
        self.deleteSecurityPolicyMap(self.sp3)
        self.removeBIO()
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.ecva1_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[1]]
        self.update_deployment_profile(sp=self.sp1, all_update=False, fwmode_update=True,
                                       interfaces=self.all_interfaces_sp1, fwmodes=self.ecva1_fwmodes)
