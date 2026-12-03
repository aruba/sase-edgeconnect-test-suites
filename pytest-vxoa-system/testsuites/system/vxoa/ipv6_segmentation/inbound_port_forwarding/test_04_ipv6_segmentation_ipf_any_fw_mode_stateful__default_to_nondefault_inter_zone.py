import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_ipf,
    pytest.mark.test_04_ipv6_segmentation_ipf_any_fw_mode_stateful__default_to_nondefault_inter_zone
]
class Test_04_ipv6_segmentation_ipf_any_fw_mode_stateful__default_to_nondefault_inter_zone(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
     VXOA-:IPF rule to send ICMPv6 traffic from source IPv6 wan0 to destination non-default segment
    Description: Create a IPF rule to send ICMP traffic from source IPv6 wan0 to destination non-default segment
    with Source IPv6: any, Destination IPv6: any. Create a ZBF rule to allow traffic from default
    segment to non-default segment, FW mode setting: Stateful
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure IPF rule with Source IPv6: wanem eth2, Destination IPv6: ecvb wan for icmp with target ip as tgb1 ip
            add different zones and configure inter zones rules.
        2.configure non-defualt on lan0.
        3.send traffic from wanem to sp.
        4.Send the ping traffic and verify that ping works ip translation.

    """

    def setUp(self):
        self.init()
        self.step.genInfo("take a backup of the deployment profile")
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.ecvb_wan0_ipv6 = self.tb_params["ECVB-WAN0-V6"]
        self.ifname = 'lan0'
        self.src_wanem_name = "SQA-AUTO24-WANEM1"
        self.flow_ips = [self.tb_params["WANEM1-ETH2-V6"]]
        self.vrf=['ADMIN','CLIENT','Default']
        self.wan_ifname='wan0'
        self.srcSubnet = self.tb_params["WANEM1-ETH2-V6"].split("::")[0] + "::/64"
        self.destSubnet =  self.ecvb_wan0_ipv6.split("::")[0] + "::/64"
        self.protocol = "any"
        self.destport = "0-65535"
        self.targetPort = "0-65535"
        self.targetIp = self.tb_params["TGB1-ETH1-V6"]
        self.b_ne = self.gmsrest.getAppliancesNepk(self.sps[1]['name'])
        self.port_configuration = [
            {
                "srcSubnet": "%s" % self.srcSubnet,
                "destSubnet": "%s" % self.destSubnet,
                "destPort": self.destport,
                "protocol": self.protocol,
                "targetIp": "%s" % self.targetIp,
                "targetPort": self.targetPort,
                "comment": "",
                "vrf_id": self.admin_id,
                "srcIf": "",
                "gms_marked": False
            }
        ]
        self.sub_interfaces = [
            {"phy_interface": "lan0",
             "vrf": self.vrf[0],
             "label": "",
             "fwmode": "",
             "zone": self.zones[1],
             "vlan": 0}]
        self.sub_interfaces1 = [
            {"phy_interface": "wan0",
             "vrf": "Default",
             "label": "",
             "fwmode": "",
             "zone": self.zones[0],
             "vlan": 0}]


    def test_04_ipv6_segmentation_ipf_any_fw_mode_stateful__default_to_nondefault_inter_zone(self):

        self.update_deployment_profile_vrf(sp=self.sps[1],only_vrf_update=True,
                                           interfaces=[self.ifname], vrfs=[self.vrf[0]],zone_update=True,
                                           zones=[self.zones[1]])
        self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True,
                                           interfaces=[self.ifname], vrfs=[self.vrf[0]], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces,zone_update=True,
                                           zones=[self.zones[1]])

        self.update_deployment_profile(sp=self.sps[1], fwmode_update=True,all_update=False,
                                           interfaces=[self.wan_ifname], fwmodes=['Stateful'],zone_update=True,
                                           zones=[self.zones[0]])
        self.update_deployment_profile(sp=self.sps[1], fwmode_update=True, all_update=False,
                                       interfaces=[self.wan_ifname], fwmodes=['Stateful'], zone_update=True,
                                       zones=[self.zones[0]],sub_int_update=True,
                                          sub_interfaces=self.sub_interfaces1)
        time.sleep(60)

        self.verify_fw_mode_on_interface(self.sps[1], self.wan_ifname, "Stateful")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1],dst_segment=self.vrf[0])
        self.addSecurityPolicy_vrf(src_zone=self.zones[1], dst_zone=self.zones[0], src_segment=self.vrf[0])
        time.sleep(90)
        self.configure_port_forwarding(self.b_ne, self.port_configuration)


        self.sendallIPv6Traffic(src_type='wanem', dst_type='tg', src=self.src_wanem_name, dst=self.tgs[1],
                                wanem_ip=self.flow_ips[0],udp_ports=[self.ports[0]], dst_ip=self.ecvb_wan0_ipv6
                                ,tcp_ports=[self.ports[1]])
        self.step.genInfo("udp traffic")
        expected_flow_details = [
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT IP',
             'value': self.ecvb_wan0_ipv6
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'Original IP',
             'value': self.targetIp
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT Port',
             'value': str(self.ports[0])
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'Original Port',
             'value':  str(self.ports[0])
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value':  self.vrf[2] + ' (0)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': self.vrf[0] + ' (%s)' % self.admin_id
             }
        ]
        self.step.genInfo("expected_flow_details: %s " % expected_flow_details)
        # verfiy flow details
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.targetIp, port=self.ports[0], sp=self.sps[1],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.step.genInfo("tcp traffic")
        expected_flow_details = [
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT IP',
             'value': self.ecvb_wan0_ipv6
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'Original IP',
             'value': self.targetIp
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT Port',
             'value': str(self.ports[1])
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'Original Port',
             'value': str(self.ports[1])
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': self.vrf[2] + ' (0)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': self.vrf[0] + ' (%s)' % self.admin_id
             }
        ]
        self.step.genInfo("expected_flow_details: %s " % expected_flow_details)
        # verfiy flow details
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.targetIp, port=self.ports[1], sp=self.sps[1],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.step.genInfo("ping traffic")
        # self.validate_ping_traffic()
        expected_flow_details = [
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT IP',
             'value': self.ecvb_wan0_ipv6
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'Original IP',
             'value': self.targetIp
             }, {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Source Segment',
                 'value': self.vrf[2] + ' (0)'
                 },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': self.vrf[0] + ' (%s)' % self.admin_id
             }
        ]
        self.step.genInfo("expected_flow_details: %s " % expected_flow_details)
        # verfiy flow details
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.targetIp, port="0", sp=self.sps[1],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))


    def tearDown(self):
        try:
            self.restore_deployment(sp=self.sps[1])
            self.resetFlows()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.abortTraffic()
            self.configure_port_forwarding(self.b_ne, [])




