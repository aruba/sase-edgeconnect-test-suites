import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.dhcp_relay_6_compact_reg
]
class TestVerifyDhcpClientAllocationWithMutipleDhcpServerConfiguredOnRelay(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_09:Verify DHCP client IP address allocation with multiple DHCP Servers configured on Relay of appliance
    author: shchen
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.wm1_eth1, self.tgb_eth1, self.tgd_eth1]  # self.wm1_eth1,
        self.tgInterface = 1
        self.dhcprelayip = self.sp1lan0
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.howmuch = 2  # not include default
        self.vlanbegin = int(re.split(r'\.', self.dhcprelayip)[1]) + 1  # 13
        self.dhcpclient = self.tgs[0]
        self.pingIp = (lab_credentials.get('ip_1192'))

    def test_relay_verify_dhcp_client_ipaddress_allocation_with_multiple_dhcp_server_configured_on_relay_of_appliance(self):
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
        self.step.genInfo("Config relay on spa.")
        self.subinterfaceNO = 0
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True, session=self.sps[0])
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])

        # Config server on wanem,tgb,tgd
        ave = self.howmuch+1
        vlan1 = self.vlanbegin-1  # include lan0
        for i, server in enumerate(self.dhcpserver):
            wanemsession = ""
            if server == self.tgd_eth1:
                wanemsession = self.tgs[3]['tgsess']
            elif server == self.tgb_eth1:
                wanemsession = self.tgs[1]['tgsess']
            elif server == self.wm1_eth1:
                wanemsession = self.wanemsession
            elif server == self.tga_eth1:
                wanemsession = self.tgs[0]['tgsess']
            self.configDHCPserveronwanem2(configFromIp=self.tga_eth1, configRouter=self.dhcprelayip,
                                          wanemsession=wanemsession, wanemnetw=self.dhcpserver[i],
                                          endIp=230, configvlan=False, vlanNetwork=vlan1, vlannum=ave)

        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient,interfaceNO=self.tgInterface, sessioninterface="lan0")
        tga_mac_addr = self.getMacAddress(tg=self.dhcpclient, interface='1')
        # Verify all vlan get ip on tga
        ipresult = self.getAllIPonTG(tgsession=self.dhcpclient)
        self.step.genInfo("Get ip from tga:%s" % ipresult)
        # More than one Discover message with the same Client MAC address is received
        devided = self.dividePackage(messResult)
        self.step.genInfo("devided:%s" % devided)
        flag = 0
        if self.beyond830:
            for info in devided:
                if self.offerTag in info:
                    assert_true("Server-ID (54), length 4:" in info or "Server-ID Option 54, length 4:" in info)
                    flag += 1
                else:
                    pass
            self.step.genInfo(flag)
            assert_true(flag > 1)
        else:
            assert_true(self.offerTag in messResult)

        self.step.genStep("Verify IP address assignment is successful")
        tgInterface = "1"
        self.beyond9330 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0424')))
        if self.beyond9330:  #due to VXOA-72354
            self.verifyAssignment(tgsession=self.tgs[0], server=self.dhcpserver[2], dhcprelayip=self.dhcprelayip, tgInterface=tgInterface)
        else:
            self.verifyAssignment(tgsession=self.tgs[0], server=self.dhcpserver[0], dhcprelayip=self.dhcprelayip, tgInterface=tgInterface)

        self.step.genStep("Verify the flows on ECVA")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        if self.beyond9330:      #due to VXOA-72354
            self.verifyFlow1(self.pingIp, self.dhcpserver[2], port1=68, port2=67, sp=self.sps[0], appExp='Bootp-dhcp')
        else:
            self.verifyFlow1(self.pingIp, self.dhcpserver[0], port1=68, port2=67, sp=self.sps[0], appExp='Bootp-dhcp')
        # self.verifyFlow1(self.dhcpserver[1], self.pingIp, port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        # self.verifyFlow1(self.pingIp, self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[3], appExp='Bootp-dhcp')

    def getAllIPonTG(self, tgsession):
        tgb_eth1Ip = self.getTgInterfaceIP(tg=tgsession)
        ipresult = [tgb_eth1Ip]