import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_with_advertise_only_routes
]
class TestIpsInlineWithAdvertiseOnlyRoutes(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify ips inline with advertise only routes and verify traffic.
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Create non-default zone
      2. Create advertise-only route 0.0.0.0/0 in above non-default zone on sp2
      3. Set IDS/IPS mode to "IPS Inline"
      4. Add security policy for src_zone="Default", dst_zone=<above_non_default_zone> and action="inspect"
      5. Send traffic from tg connected to local appliance to some random internal subnet so that
         it takes Bonded Tunnel using advertise-only route
      6. Verify flow details
    """

    def init(self):
        self.zones = ['Zone1']

    def test_ips_inline_with_advertise_only_routes(self):
        self.add_zones(zones=self.zones)
        zone_id = self.get_zone_id_vrf(zone_name=self.zones[0])
        self.create_static_route(self.sp2, subnet=("0.0.0.0/0"), nhop=("0.0.0.0"), metric=50, zone_id=zone_id)
        self.apply_ids_ips(mode='ips_inline')
        self.verify_ids_ips_state(mode='ips_inline')
        src_zone = "Default" + " (" + "0" + ")"
        dst_zone = self.zones[0] + " (" + str(zone_id) + ")"
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone=self.zones[0], action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': "to_%s_%s" % (self.sp2['name'], self.BIO)
            },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
            },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Strict"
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
        # Use some random internal subnet for traffic destination
        # so that it takes Bonded Tunnel using advertise only route
        dst_ip = (lab_credentials.get('ip_1871'))
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False,
                            src_type='tg', dst_type='tg', dst_ip=dst_ip, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        self.flow_index = -1
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=dst_ip, port=self.ports[0], sp=self.sp1,
                                  multiple_details=True, expected_flow_details=expected_flow_details))

    def clear_config(self):
        self.delete_static_routes(self.sp2)
