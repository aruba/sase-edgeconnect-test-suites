import lab_credentials
import time

import pytest
import unittest

from api.common.gms_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_edge_ha,
    pytest.mark.test_003_dhcpv6_reip_edge_ha
]

class test_003_dhcpv6_reip_edge_ha(InterfaceAsTunnelSourceTemp, unittest.TestCase):
    """
    Test Case to verify DHCPv6 Re-ip on WAN interface configured as Tunnel Source in Edge HA setup
    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source and DORA Process Restart

    author: nikhitha

    steps:
    1. COnfigure IPv6 Static IP on WAN0 interface of Appliance C
    2. Configure DHCPv6 on WAN0 interface and HA interface of Appliance A and B
    3. Wait for tunnels to come up
    4. Get initial Tunnel ID and Appliance IP from CLI
    5. Send Traffic and verify flows are going through
    6. Login to WANEM and bring down the Interface (next-hop unreachable)
    7. Bring up the WANEM interface
    8. Check tcpdump on Appliance to verify the SARR (Solicit, Advertise, Request, Reply) process is happening
    9. Login to Appliance CLI and verify tunnel has same Tunnel ID
    10. Verify NATD status is Completed
    11. Send Traffic and verify flows are going through
    12. Restore original Static IP configuration on WAN0 interface of Appliance A, B and C

    """

    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGC2'
        self.tgs_name = [self.src_tg, self.dst_tg]
        self.expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'newoverlay'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO17-ECVC_newoverlay'
             }
        ]
        self.intf_mode = 'dhcpv6'

        self.new_static_ip = (lab_credentials.get('ip6_0134'))
        self.new_next_hop = (lab_credentials.get('ip6_0135'))

        self.ha_ipv4_ip = '169.254.1.'
        self.ha_ipv6_ip = ('fd00::a9fe:')

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']

    def before(self):

        self.step.genStep("Configure IPv6 Static IP on WAN0 interface of Appliance C")
        self.config_static_ip_on_wan_intf(sp=self.sps[2], ip=self.new_static_ip, nexthop=self.new_next_hop, wan_intf='wan0', version=6, label='MPLS1')

        self.step.genStep("Configure DHCPv6 on WAN0 interface and HA interface of Appliance A")
        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.a_ne))
        for modeIf in app1_deployment["modeIfs"]:
            if modeIf["ifName"] == "wan0":
                modeIf["applianceIPs"][0]['ip'] = ""
                modeIf["applianceIPs"][0].pop('mask', None)
                modeIf["applianceIPs"][0]['wanNexthop'] = ""
                modeIf["applianceIPs"][0]['dhcp'] = True
                modeIf["applianceIPs"][0]['version'] = 6
                modeIf["applianceIPs"][0]['intf_mode'] = self.intf_mode
                modeIf["applianceIPs"][0]['label'] = "1"
            elif modeIf["ifName"] == "lan1" and  modeIf["applianceIPs"][0]['wanSide']== True:
                modeIf["applianceIPs"][0]['ip'] = self.ha_ipv4_ip+'1'
                modeIf["applianceIPs"][0]['mask'] = '30'
                modeIf["applianceIPs"][0]['wanNexthop'] = self.ha_ipv4_ip+'2'
                modeIf["applianceIPs"][0]['vlan'] = 100
            elif modeIf["ifName"] == "lan1" and modeIf["applianceIPs"][0]['lanSide']== True:
                modeIf["applianceIPs"][0]['ip'] = self.ha_ipv6_ip + '2'
                modeIf["applianceIPs"][0]['mask'] = '126'
                modeIf["applianceIPs"][0]['wanNexthop'] = self.ha_ipv6_ip + '1'
                modeIf["applianceIPs"][0]['vlan'] = 101
        self.step.genInfo("Deployment configuration for Appliance A %s" % app1_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.a_ne), app1_deployment)

        self.step.genStep("Pass REST call to configure DHCPv6 on the HA interface of Appliance B")
        app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.b_ne))
        for modeIf in app2_deployment["modeIfs"]:
            if modeIf["ifName"] == "lan1" and modeIf["applianceIPs"][0]['wanSide']== True:
                modeIf["applianceIPs"][0]['ip'] = self.ha_ipv6_ip + '1'
                modeIf["applianceIPs"][0]['mask'] = '126'
                modeIf["applianceIPs"][0]['wanNexthop'] = self.ha_ipv6_ip + '2'
                modeIf["applianceIPs"][0]['vlan'] = 101
            elif modeIf["ifName"] == "lan1" and modeIf["applianceIPs"][0]['lanSide']== True:
                modeIf["applianceIPs"][0]['ip'] = self.ha_ipv4_ip + '2'
                modeIf["applianceIPs"][0]['mask'] = '30'
                modeIf["applianceIPs"][0]['wanNexthop'] = ''
                modeIf["applianceIPs"][0]['vlan'] = 100
        self.step.genInfo("Deployment configuration for Appliance B %s" % app2_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.b_ne), app2_deployment)

        self.step.genStep("Wait for tunnels to come up")
        time.sleep(200)

    def restore(self):

        self.step.genStep("Restore original Static IP configuration on WAN0 interface of Appliance A")
        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.a_ne))
        for modeIf in app1_deployment["modeIfs"]:
            if modeIf["ifName"] == "wan0":
                modeIf["applianceIPs"][0]['ip'] = self.tb_params["ECVA-WAN0"]
                modeIf["applianceIPs"][0]['mask'] = '24'
                modeIf["applianceIPs"][0]['wanNexthop'] = self.tb_params["ECVA-WAN0-NEXTHOP"]
                modeIf["applianceIPs"][0]['dhcp'] = False
                modeIf["applianceIPs"][0]['version'] = 4
                modeIf["applianceIPs"][0]['intf_mode'] = 'static'
                modeIf["applianceIPs"][0]['label'] = "1"
            elif modeIf["ifName"] == "lan1" and modeIf["applianceIPs"][0]['lanSide']== True:
                modeIf["applianceIPs"][0]['ip'] = self.ha_ipv4_ip+'6'
                modeIf["applianceIPs"][0]['mask'] = '30'
                modeIf["applianceIPs"][0]['wanNexthop'] = ''
        self.step.genInfo("Deployment configuration for Appliance A %s" % app1_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.a_ne), app1_deployment)

        self.step.genStep("Restore original Static IP configuration on WAN0 interface of Appliance B")
        app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.b_ne))
        for modeIf in app2_deployment["modeIfs"]:
            if modeIf["ifName"] == "lan1" and modeIf["applianceIPs"][0]['wanSide']== True:
                modeIf["applianceIPs"][0]['ip'] = self.ha_ipv4_ip+'5'
                modeIf["applianceIPs"][0]['mask'] = '30'
                modeIf["applianceIPs"][0]['wanNexthop'] = self.ha_ipv4_ip+'6'
                break
        self.step.genInfo("Deployment configuration for Appliance B: %s" % app2_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.b_ne), app2_deployment)

        self.step.genStep("Restore original Static IP configuration on WAN0 interface of Appliance C")
        self.config_static_ip_on_wan_intf(sp=self.sps[2], ip=self.tb_params["ECVC-WAN0"],
                                          nexthop=self.tb_params["ECVC-WAN0-NEXTHOP"], wan_intf='wan0', version=4,
                                          label='MPLS1')
        time.sleep(60)


    def test_003_dhcpv6_reip_edge_ha(self):
        self.InterfaceAsTunnelSourceTemp()



