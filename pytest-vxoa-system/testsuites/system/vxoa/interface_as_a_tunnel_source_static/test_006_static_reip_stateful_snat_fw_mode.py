import pytest
import time
import unittest

from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_static,
    pytest.mark.test_006_static_reip_stateful_snat_fw_mode
]


class test_006_static_reip_stateful_snat_fw_mode(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify Static Re-ip on WAN interface configured as Tunnel Source in Stateful+SNAT Firewall mode
    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source

    author: nikhitha

    steps:
    1. Set the Firewall Mode on wan0 interface of Appliance A as Stateful+SNAT
    2. Get initial Tunnel ID and Appliance IP from CLI
    3. Send Traffic and verify flows are going through
    4. Re-ip wan0 interface using a different Static IP
    5. Verify Tunnel has same Tunnel ID and the given Static IP
    6. Verify NATD status is Completed
    7. Send Traffic and verify flows are going through
    """

    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGB1'
        self.tgs_name = [self.src_tg, self.dst_tg]
        self.firewall_mode = 'StatefulSNAT'
        self.intf_mode = 'static'

    def before(self):
        self.update_deployment_profile(sp=self.sps[0], all_update=False, fwmode_update=True, interfaces=['wan0'],
                                       fwmodes=[self.firewall_mode])
        self.expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'newoverlay'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO11-ECVB_newoverlay'
             }
        ]

    def restore(self):
        self.update_deployment_profile(sp=self.sps[0], all_update=False, fwmode_update=True, interfaces=['wan0'],
                                       fwmodes=['AllowAll'])
        self.config_static_ip_on_wan_intf(sp=self.sps[0], ip=self.tb_params["ECVA-WAN0"],
                                          nexthop=self.tb_params["ECVA-WAN0-NEXTHOP"], wan_intf='wan0', version=4,
                                          label='MPLS1')
        time.sleep(200)

    def test_006_static_reip_stateful_snat_fw_mode(self):
        self.InterfaceAsTunnelSourceTemp()