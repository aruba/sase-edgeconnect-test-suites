import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_enable_port_forwarding_with_snat_and_configure_lan_dnat
]
class TestEnablePortForwardingWithSnatAndConfigureLanDNAT(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53402:Enable port forwarding with snat and configure lan d-NAT and make sure it works
    author: Roxanne
    """
    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        self.src_subnet = ("0.0.0.0/0")
        #self.dst_subnet = "<redacted-ip>/32"
        self.dst_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.trans_src = ""
        self.trans_dst = self.tgb['datapath_ip'] + '/32'

    def configNATPool(self, sp):
        pass

    def test_enable_port_forwarding_with_snat_and_configure_lan_dnat(self):
        self.systemVxoaBranchNatTemp()

    def configurePortForwarding(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        port_configuration = [
            {
                "srcSubnet": self.src_subnet,
                "destSubnet": self.trans_dst,
                "destPort": "0",
                "protocol": "icmp",
                "targetIp": self.nat_ip,
                "targetPort": "0",
                "comment": ""
            }
        ]
        postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % self.nepk, port_configuration)

    def removeInboundPortForwardingRule(self):
        self.step.genStep("Remove inbound port forwarding rule.")
        postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % self.nepk, [])

    def configureProtocals(self):
        self.configureFirewallSetting(self.security_modes[2])
        self.configurePortForwarding()

    def after(self):
        self.configureFirewallSetting(self.security_modes[0])
        self.removeInboundPortForwardingRule()
