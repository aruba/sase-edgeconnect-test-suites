import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systest_dhcp,
    pytest.mark.dhcp_relay,
    pytest.mark.test_verify_lan_interfaces_from_gms
]
class TestVerifyLanDhcpRelayConfigurationFromGMS(SystemVxoaDhcpRelayTemp, TestCase):
    """
    dhcp-relay_04:Creation of DHCP Relay on the appliance LAN interfaces & verifying the config from Orchestrator
    author: Roxanne
    """

    def init(self):
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in self.appliances if x['hostName'].endswith('B')][0]['id']

    def test_verify_lan_interfaces_from_gms(self):
        self.setupDHCPRelay(self.dhcpserver, self.policy[0])
        #self.interfaceNO = 1
        #self.setupDHCPRelay(self.interfaceNO, self.dhcpserver, self.policy[0])
        self.reboot_appliance()
        self.verifyDHCPRelayConfigurationByCLI()

    def setupDHCPRelay(self, dhcpserver, policy, enabled=True):
        self.step.genStep("Configure DHCP Relay on Lan interfaces from GMS")
        json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)

        self.step.genInfo(json_data)
        for i in range(2):
            json_data["modeIfs"][i]["applianceIPs"][0]["dhcpd"] = {}
            json_data["modeIfs"][i]["applianceIPs"][0]["dhcpd"]["type"] = "relay"
            json_data["modeIfs"][i]["applianceIPs"][0]["dhcpd"]["server"] = {}
            json_data["modeIfs"][i]["applianceIPs"][0]["dhcpd"]["relay"] = {}

            json_data["modeIfs"][i]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = dhcpserver
            json_data["modeIfs"][i]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = enabled
            json_data["modeIfs"][i]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = policy

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, json_data)
        time.sleep(10)

    def restoreDHCPConfiguration(self):
        self.step.genStep("Set dhcp relay on spb to none from GMS.")
        json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)

        self.step.genInfo(json_data)
        flag = False
        for i in range(2):
            if "dhcpd" in list(json_data["modeIfs"][i]["applianceIPs"][0].keys()):
                json_data["modeIfs"][i]["applianceIPs"][0]["dhcpd"]["type"] = "none"
                flag = True

        if flag:
            ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, json_data)
            self.step.genInfo(ret)
