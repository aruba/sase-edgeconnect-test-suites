import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_wan_to_lan_traffic
]


class TestIpsInlineWanToLanTraffic(SystemVxoaIDSIPSTemp, TestCase):
    """
    TE-1378: IDS/IPS WAN to LAN Traffic
    This test verifies IPS inline inspection and security policy enforcement for traffic between WAN and LAN on VXOA appliance.

    Category/group:Security
    Feature:IDS/IPS

    Steps:
    1. Configure ips inline and apply default profile
    2. Run traffic between wanem and tga2.
    3. Verify that flows are inspected by IPS inline and allowed by the security policy.

    author: npadala
    """

    def test_ips_inline_wan_to_lan_traffic(self):
        self.update_deployment_profile_vrf(sp=self.sp1, all_update=False, only_vrf_update=True,
                                           interfaces=[self.sp1_intf_to_tg], vrfs=["Default"], zones=["Default"])
        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile="Default")
        dst_seg = src_seg = "Default (0)"
        src_zone = dst_zone = "Default (0)"

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Strict"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': "Allow"
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             }
        ]
        self.sendallTraffic(src=self.traffic_src3, dst=self.traffic_dst2, src_ip=self.flow_src_ip3, ping=False,
                            src_type='wanem', wanem_ip=self.flow_src_ip3, dst_type='tg', dst_ip=self.flow_dst_ip3,
                            tcp_ports=[self.ports[0]])
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, port=self.ports[0], sp=self.sp1,
                                  multiple_details=True, expected_flow_details=expected_flow_details))
        assert_false(
            self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, port=self.ports[0], sp=self.sp1,
                                  section='General', sub_section='Stats', flow_field="Outbound Ratio", value=''))
        assert_false(
            self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, port=self.ports[0], sp=self.sp1,
                                  section='General', sub_section='Stats', flow_field="Inbound Ratio", value=''))
