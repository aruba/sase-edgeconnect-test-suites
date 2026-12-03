import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_relay_verify_dhcp_offer_ack_attacks_from_server_network
]
class TestRelayVerifyDhcpOfferAckAttacksFromServerNetwork(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_42: Verification of DHCP Relay when client initiates DHCP inform messages
    author: shchen
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.wm1_eth1]
        self.tgInterface = 1
        self.dhcprelayip = self.sp1lan0
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.dhcpclient = self.tgs[0]
        self.pingIp = (lab_credentials.get('ip_1192'))

    def test_relay_verify_dhcp_offer_ack_attacks_from_server_network(self):
        self.stopDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.tgs[0]['tgsess'])
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        self.stopDHCPServer(self.tgs[3]['tgsess'])
        self.restoreDeployment()
        # configure mgmt route
        self.addMGMTRouteOnAppliance(spsession=self.spsessions[0])
        # Config overlay
        self.configLabelsOnSP()
        self.configOverlay()
        self.dhcpclient['tgsess'].execute("ping %s &" % self.tgb_eth1)
        self.verifyFlow1(self.tga_eth1, self.tgb_eth1, port1=0, port2=0, sp=self.sps[0], appExp="Icmp")
        self.dhcpclient['tgsess'].execute("killall ping")
        self.step.genStep("Config relay on spa.")
        self.subinterfaceNO = 0
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True, session=self.sps[0])
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])
        # Config server on wanem
        self.configDHCPserveronwanem2(configFromIp=self.tga_eth1, configRouter=self.dhcprelayip,
                                      wanemsession=self.wanemsession, wanemnetw=self.dhcpserver[0],
                                      endIp=230, configvlan=False, vlanNetwork=12, vlannum=3)
        self.step.genStep("From WANEM, simulate DHCP Offer messages to the Relay agent IP address on LAN0 ")
        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient,
                                            interfaceNO=self.tgInterface, sessioninterface="lan0")
        tga_mac_addr = self.getMacAddress(tg=self.dhcpclient, interface='1')
        # Verify all vlan get ip on tga
        ipresult = self.getAllIPonTG(tgsession=self.dhcpclient)
        self.step.genInfo("Get ip from tga:%s" % ipresult)
        assert_true(self.offerTag in messResult)
        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.pingIp, self.dhcpserver[0], port1=68, port2=67, sp=self.sps[0], appExp='Bootp-dhcp')

        self.step.genStep("Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def getAllIPonTG(self, tgsession):
        tgb_eth1Ip = self.getTgInterfaceIP(tg=tgsession)
        ipresult = [tgb_eth1Ip]