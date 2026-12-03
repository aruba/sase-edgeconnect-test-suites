import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_ipf,
    pytest.mark.test_12_ipv6_segmentation_ipf_icmp_fw_mode_statefulsnat_default_to_nondefault_vlan
]
class Test_12_ipv6_segmentation_ipf_icmp_fw_mode_statefulsnat_default_to_nondefault_vlan(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:IPF rule to send ICMPv6 traffic from source IPv6 wan0 to destination non-default segment
    Description: Create a IPF rule to send ICMP traffic from source IPv6 wan0 to destination non-default segment
    with Source IPv6: any, Destination IPv6: any. Create a ZBF rule to allow traffic from default
    segment to non-default segment, FW mode setting: Stateful
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure IPF rule with Source IPv6: any, Destination IPv6: any port : 0 for icmp with target ip as tgb1 ip.
        2.configure non-defualt on lan0.
        3.send traffic from wanem to sp.
        4.Send the ping traffic and verify that ping works ip translation.

    """

    def setUp(self):
        self.init()
        self.ecvb_wan0_1_ipv6 = (lab_credentials.get('ip6_0934'))
        self.ecva_wan0_ipv6_next_hop = self.tb_params["ECVA-WAN0-V6-NEXTHOP"]
        self.ecvb_wan0_1_ipv6_next_hop = (lab_credentials.get('ip6_0935'))
        self.step.genInfo("take a backup of the deployment profile")
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.ecvb_wan0_ipv6 = self.ecvb_wan0_1_ipv6
        # self.mask = 24
        self.ifname = 'lan0'
        self.src_wanem_name = "SQA-AUTO24-WANEM1"
        self.flow_ips = [self.ecvb_wan0_1_ipv6_next_hop]
        self.vrf=['ADMIN','CLIENT','Default']
        self.wan_ifname='wan0'
        self.srcSubnet = ("::/0")
        self.destSubnet = ("::/0")
        self.protocol = "icmp"
        self.destport = "0"
        self.targetPort = "0"
        self.targetIp = self.tb_params["TGB1-ETH1-V6"]
        self.b_ne = self.gmsrest.getAppliancesNepk(self.sps[1]['name'])
        self.port_configuration = [
        {
            "srcSubnet": "%s" % self.srcSubnet,
            "destSubnet": "%s" % self.destSubnet,
            "destPort": self.destport,
            "protocol":  self.protocol,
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
             "zone": "Default",
             "vlan": 0}]
        self.sub_interfaces1 = [
            {"phy_interface": "wan0",
             "vrf": "Default",
             "label": "",
             "fwmode": "",
             "zone": 'Default',
             "vlan": 1}]
        self.ecvb_wan0_ipv6_next_hop = self.tb_params["ECVB-WAN0-V6-NEXTHOP"]
        self.ecvb_wan0_1_ipv6 = (lab_credentials.get('ip6_0934'))
        self.ecvb_wan0_ipv6_next_hop = self.tb_params["ECVB-WAN0-V6-NEXTHOP"]
        self.ecvb_wan0_1_ipv6_next_hop = (lab_credentials.get('ip6_0935'))
        self.sub_intf_id = "eth2.1"
        self.vlan = 1
        self.wanem1_sess = createWanemCliSession()

        self.mask=64


    def test_12_ipv6_segmentation_ipf_icmp_fw_mode_statefulsnat_default_to_nondefault_vlan(self):
        self.update_deployment_profile_vrf(sp=self.sps[1],only_vrf_update=True,
                                           interfaces=[self.ifname], vrfs=[self.vrf[0]])
        self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True,
                                           interfaces=[self.ifname], vrfs=[self.vrf[0]], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces)

        self.update_deployment_profile_vrf(sp=self.sps[1], fwmode_update=True,all_update=False,
                                           interfaces=[self.wan_ifname], fwmodes=['StatefulSNAT'])#,sub_int_update=True,
                                           # sub_interfaces=self.sub_interfaces1)#add_vlan_id=True, vlan_update=True)
        self.add_sub_interface(self.sps[1], self.wan_ifname, self.ecvb_wan0_1_ipv6, vlan=self.vlan, mask=self.mask,
                               wanNexthop=self.ecvb_wan0_1_ipv6_next_hop, update_dep={}, zone_update=False)
        self.config_sub_int_on_tg_or_wanem(self.wanem1_sess, self.ecvb_wan0_1_ipv6_next_hop, self.sub_intf_id,
                                           action="add", vlan=self.vlan,ipv4=False,intf='eth2')
        time.sleep(60)

        self.verify_fw_mode_on_interface(self.sps[1], self.wan_ifname, "StatefulSNAT",intf_id=1)

        self.configure_port_forwarding(self.b_ne, self.port_configuration)
        self.addSecurityPolicy_vrf(dst_segment=self.vrf[0])
        time.sleep(60)

        self.sendallIPv6Traffic(src_type='wanem', dst_type='sp', src=self.src_wanem_name, dst=self.sps[1],
                                wanem_ip=self.flow_ips[0], ping_sp=True, dst_ip=self.ecvb_wan0_ipv6)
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
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.targetIp, port="0", sp=self.sps[1],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))




    def tearDown(self):
        try:
            self.restore_deployment(sp=self.sps[1])
            self.config_sub_int_on_tg_or_wanem(self.wanem1_sess, self.ecvb_wan0_ipv6_next_hop, self.sub_intf_id,
                                              action="del", vlan=self.vlan, ipv4=False,intf='eth2')
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.configure_port_forwarding(self.b_ne, [])
            self.abortTraffic(only_source=True)




