import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.cli.configurationcli import *
from configparser import ConfigParser
import os, sys
from conftest import assert_true

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_mini,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_dhcpv6,
    pytest.mark.test_000_interface_as_tunnel_source_dhcpv6_setup
]
class test_000_interface_as_tunnel_source_dhcpv6_setup(InterfaceAsTunnelSourceTemp, TestCase):
    """
    Setup File for DHCPv6 testcases under ESW-921: Interface as Tunnel Source and DORA Process Restart

    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source and DORA Process Restart
    author: nikhitha

    steps:
    1. Configure dhcpd6 and radvd services on wanem
    2. Enable Restart DHCP
    3. Create Business Intent Overlay
    4. Change WAN interface labels on both appliances
    5. Apply overlay to both the appliances

    """
    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGB1'
        self.tgs_name = [self.src_tg, self.dst_tg]
        self.new_static_ip = (lab_credentials.get('ip6_0132'))
        self.new_next_hop = (lab_credentials.get('ip6_0133'))

    def test_000_interface_as_tunnel_source_dhcpv6_setup(self):

        self.configWanemDhcpdServices(intf_mode='dhcpv6')

        self.step.genStep("Enable Restart DHCP on Appliance A")
        self.enableDisableRestartDhcp(sp=self.sps[0], enable=True)

        self.step.genStep("Appliance A: Change wan0 label to MPLS1 and wan1 label to MPLS2")
        self.update_deployment_profile(sp=self.sps[0], all_update=False, label_update=True, interfaces=["wan0", "wan1"], labels=["MPLS1", "MPLS2"], fwmodes='Allow All')

        self.step.genStep("Appliance B: Change wan0 label to MPLS1 and wan1 label to MPLS2")
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, interfaces=["wan0", "wan1"], labels=["MPLS1", "MPLS2"], fwmodes='Allow All')

        overlay_acl = "{\"data\":{\"Overlay_newoverlay\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
        overlay_data = {"name": "newoverlay", "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"overlayAcl": overlay_acl},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels['MPLS1']], "secondary": [self.wan_labels['MPLS2']],
                                     "backup": []},
                        "bondingPolicy": "2",
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}}

        self.createBIO(BIOdetail=overlay_data)
        self.applyBIO(BIO='newoverlay')

        self.config_static_ip_on_wan_intf(sp=self.sps[1], ip=self.new_static_ip, nexthop=self.new_next_hop, wan_intf='wan0', version=6, label='MPLS1')
        self.config_dhcp_ip_on_wan_intf(sp=self.sps[0], wan_intf='wan0', version=6, label='MPLS1')

        self.step.genStep("Wait for tunnels to come up")
        time.sleep(200)

    def tearDown(self):
        try:
            self.step.genInfo("Teardown")
            self.step.genInfo("Closing the SP sessions")
            self.ecva.close()
            self.step.genStep('Close wanem session.')
            closeWanemCliSession(self.wanem_sess)
            self.step.genStep("Clear all TG Infos")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)