import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_w2l,
    pytest.mark.test_tc21_w2l_traffic_over_sdwan_fabric_wan_statefull_snat_and_ipf
]
class TestTc21W2LTrafficOverSdwanFabricWanStatfullSnatAndIpf(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68977: Send the packet passthrough over wan interface of an appliance. Make sure that the packet is received on “Stateful” or “Stateful+SNAT” interface.
    Make sure that the flow is new inbound flow and there is no inbound port forwarding rule match. Verify that the packet is dropped.
    Send the packet passthrough over wan interface of an appliance. Make sure that the packet is received on “Stateful” or “Stateful+SNAT” interface.
    Make sure that the flow is not a new inbound flow. Apply port forwarding rule (D-NAT). Check if the route lookup route is found on LAN interface.
    If wan to lan zone is permitted send the packet through lan interface’s passthrough tunnel. Else drop the packet.
    Testplan tc no: 20, 21
    Test steps:
    1. Add trust zone to lan0 interface and untrust zone to BIO.
    2. Update firewall mode to statfull+snat for wan0 interface on ecva1
    3. configure vrrp between ecva1 and ecva2
    4. Create BIO with local breakout as pref policy and apply BIO to all appliances
    5. Verify the ping traffic from wanem1 to ecva1-wan0 intf, flow should not allowed on statefull+sant intf
    6. Verify flow count 0
    7. Add IPF rule to allow wan side traffic to appliance(ecva1)
    8. Add security policy to permit from default to trust zone traffic
    9. Verify the ping traffic from wanem1 to ecva1-wan0 intf, flow should allowed on statefull+sant intf
    10. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_w2l
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  #lan0
        self.all_interfaces_sp1 = [self.dep_interfaces[3], self.dep_interfaces[5], self.dep_interfaces[0],
                               self.dep_interfaces[1]]
        self.zones = [self.trust_zone]
        self.ecva1_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[1], self.dep_fwmodes[1]]
        self.all_wanem_sess = []
        if self.wanem_names:
            wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
            for wanem in wanems:
                if self.wanem_names[0] in wanem['name']:
                    self.wanem_sess = session.Wan_Emulator(wanem, ssh_private_key=None)
                    self.all_wanem_sess.append(self.wanem_sess)

    def test_tc21_w2l_traffic_over_sdwan_fabric_wan_statefull_snat_and_ipf(self):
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
        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.flow_count = 0
        expected_flow_details_sp1 = []
        self.sendallTraffic(src=self.wanem_names[0], dst=self.sps[0], src_type='wanem',
                            wanem_ip=self.tb_params['wanem-eth1'], dst_type='sp', src_ip=self.tb_params['wanem-eth1'],
                            dst_ip=self.tb_params['ecva1-wan0'], ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['wanem-eth1'], dst_ip=self.flow_src_ip1, sp=self.sp1, port=0,
                                          expected_flow_details=expected_flow_details_sp1))

        self.abortTraffic()
        self.resetFlows()
        self.add_ipf_rule(src_subnet=self.tb_params['wanem-eth1'] + "/32",
                          dst_subnet=self.tb_params['ecva1-wan0'] + "/32",
                          dst_port="0", protocol="icmp", target_ip=self.flow_src_ip1, target_port="0")
        self.addSecurityPolicy(self.sp1, src_zone='Default', dst_zone=self.trust_zone, action="allow", priority='10')

        src_zone = "Default (0)"
        dst_zone = self.trust_zone + " (" + str(self.trust_zone_id) + ")"
        map_name = "Default to {} (0_{})".format(self.trust_zone, self.trust_zone_id)
        expected_flow_details_sp2 = [
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': str(self.security_map_prio)},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': 'PortForward Passthru'},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': ''},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.pt_mpls1_wan0},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.pt_mpls1_wan0},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.pt_mpls1_wan0 + " (wan0)"},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'}]
        self.sendallTraffic(src=self.wanem_names[0], dst=self.sps[0], src_type='wanem',
                            wanem_ip=self.tb_params['wanem-eth1'], dst_type='sp', src_ip=self.tb_params['wanem-eth1'],
                            dst_ip=self.tb_params['ecva1-wan0'], ping=True, tcp_ports=[], udp_ports=[])
        self.flow_count = 1
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['wanem-eth1'], dst_ip=self.flow_src_ip1, sp=self.sp1,
                                          port=0, multiple_details=True, expected_flow_details=expected_flow_details_sp2))

    def after(self):
        self.deleteSecurityPolicyMap(self.sp1)
        self.del_ipf_rule(self.sp1)
        self.removeBIO()
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.ecva1_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[1]]
        self.update_deployment_profile(sp=self.sp1, all_update=False, fwmode_update=True,
                                       interfaces=self.all_interfaces_sp1, fwmodes=self.ecva1_fwmodes)
        for wanem_sess in self.all_wanem_sess:
            wanem_sess.close()
