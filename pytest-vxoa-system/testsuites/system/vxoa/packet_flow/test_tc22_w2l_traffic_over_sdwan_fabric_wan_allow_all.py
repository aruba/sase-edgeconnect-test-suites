import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_w2l,
    pytest.mark.test_tc22_w2l_traffic_over_sdwan_fabric_wan_allow_all
]
class TestTc22W2LTrafficOverSdwanFabricWanAllowAll(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68978: Send the packet passthrough over wan interface of an appliance. Make sure that the packet is received on “Allow ALL” interface.
    Check if the route lookup route is found on LAN interface. If wan to lan zone is permitted send the packet through lan interface’s passthrough tunnel.
    Else drop the packet.
    Testplan tc no: 23
    Test steps:
    1. Add trust zone to lan0 interface and untrust zone to BIO.
    2. Update firewall mode to AllowAll for wan0 interface on ecva1
    3. configure vrrp between ecva1 and ecva2
    4. Create BIO with local breakout as pref policy and apply BIO to all appliances
    5. Add static route with subnet tga2 eth1 ip and nexthop is vr1-eth1 ip
    8. Add security policy to permit from default to trust zone traffic
    9. Verify the ping traffic from wanem1 to ecva1-wan0 intf, flow should allowed on AllowAll intf
    10. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_w2l
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface2]  # lan0
        self.all_interfaces_sp1 = [self.dep_interfaces[3], self.dep_interfaces[5], self.dep_interfaces[0],
                                   self.dep_interfaces[1]]
        self.zones = [self.trust_zone]
        self.ecva1_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[1]]
        self.all_wanem_sess = []
        if self.wanem_names:
            wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
            for wanem in wanems:
                if self.wanem_names[0] in wanem['name']:
                    self.wanem_sess = session.Wan_Emulator(wanem, ssh_private_key=None)
                    self.all_wanem_sess.append(self.wanem_sess)

    def test_tc22_w2l_traffic_over_sdwan_fabric_wan_allow_all(self):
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
        data1 = {"prefix": {self.tb_params['tga2-eth1']+"/32": {
            "nhop": {self.tb_params['VR1-G1']: {"interface": {self.dep_interfaces[5]: {"dir": "ANY", "metric": 50}}}}}}}
        self.addSubnets(self.sp1, data=data1)
        self.addSecurityPolicy(self.sp1, src_zone='Default', dst_zone=self.trust_zone, action="allow", priority='10')
        src_zone = "Default (0)"
        dst_zone = self.trust_zone + " (" + str(self.trust_zone_id) + ")"
        map_name = "Default to {} (0_{})".format(self.trust_zone, self.trust_zone_id)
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.pt_mpls1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.pt_mpls1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'wan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan2'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.pt_mpls1_catchall + ' (wan0)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': (lab_credentials.get('ip_0742') + ',lan2')}]
        self.sendallTraffic(src=self.wanem_names[0], dst=self.traffic_src2, src_type='wanem',
                            wanem_ip=self.tb_params['wanem-eth1'], dst_ip=self.tb_params['tga2-eth1'],
                            ping=True, tcp_ports=[], udp_ports=[])
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['wanem-eth1'], dst_ip=self.flow_src_ip2, sp=self.sp1, port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def after(self):
        self.deleteSecurityPolicyMap(self.sp1)
        del_subnet = ['no subnet {} nexthop {} interface {}'.format(self.tb_params['tga2-eth1']+"/32",
                                                                    self.tb_params['VR1-G1'], self.dep_interfaces[5])]
        self.delSubnets(self.allspsessions[0], data=del_subnet)
        self.removeBIO()
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.ecva1_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[1]]
        self.update_deployment_profile(sp=self.sp1, all_update=False, fwmode_update=True,
                                       interfaces=self.all_interfaces_sp1, fwmodes=self.ecva1_fwmodes)
        for wanem_sess in self.all_wanem_sess:
            wanem_sess.close()
