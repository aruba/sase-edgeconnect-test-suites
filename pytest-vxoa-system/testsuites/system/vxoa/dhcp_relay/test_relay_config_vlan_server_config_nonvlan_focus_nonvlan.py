import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_relay_config_vlan_server_config_nonvlan_focus_nonvlan
]
class TestDhcpRelayFocusNonvlan(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_24:Verify DHCP Relay functionality with Relay Agent is configured on VLAN interface and the DHCP Server is configured on non-vlan interface of the appliance
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tgb_eth1, self.tgd_eth1]  # offshore8:self.wm1_eth1,self.tgb_eth1
        self.tgInterface = 1
        self.dhcprelayip = self.sp1lan0
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.howmuch = 6  # not include default
        self.vlanbegin = int(re.split(r'\.', self.dhcprelayip)[1]) + 1  # 13
        self.dhcpclient = self.tgs[0]

    def test_relay_config_vlan_server_config_nonvlan_focus_nonvlan(self):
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

        self.step.genInfo("Config relay and tg vlan...")
        i = 0
        vlanNetwork = self.vlanbegin
        self.subinterfaceNO = 0
        # Config server on SP1 lan0
        subneta = '.'.join(re.split(r'\.', self.dhcprelayip)[0:3])
        self.setupDHCPServerSP(self.interfaceNO, subinterfaceNO=0, serversubnet="%s.0/24" % subneta,
                               startip="%s.30" % subneta,
                               endip="%s.230" % subneta, servergw=[self.dhcprelayip], session=self.sps[0])

        #self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,session=self.sps[0])
        while i < self.howmuch:
            # Config relay on ECVA
            vlanrelayip = self.dhcprelayip.replace("%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                 re.split(r'\.', self.dhcprelayip)[1],
                                                                 re.split(r'\.', self.dhcprelayip)[2]),
                                                   "%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                 vlanNetwork,
                                                                 re.split(r'\.', self.dhcprelayip)[2]))
            command = ["system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s" % (vlanrelayip, vlanNetwork)]
            list(map(lambda x: self.spsessions[0].execute(x), command))
            # Config VLAN on tga
            self.dhcpclient['tgsess'].execute("ifdown eth1")
            self.__enableDHCPInterface(tg=self.dhcpclient, interfaceNO=1, vlanId=vlanNetwork)
            # Config DHCP Relay on SP1
            self.subinterfaceNO = i + 1
            # self.subinterfaceNO=0 is lan0, =1+ is vlan begin
            self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,
                                session=self.sps[0])
            i = i+1
            vlanNetwork = vlanNetwork+1
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])

        #Config server on tgb,tgd
        ave = int((self.howmuch)/len(self.dhcpserver))
        vlan1 = self.vlanbegin
        for i, server in enumerate(self.dhcpserver):
            vlan2 = vlan1+(i*ave)
            wanemsession=""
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
                                              endIp=230, configvlan=True, vlanNetwork=vlan2, vlannum=ave)

        messResult=self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient, interfaceNO=self.tgInterface, sessioninterface="lan0")
        assert_true(self.discoverTag in messResult)
        assert_true(self.offerTag in messResult)

        # Verify all vlan get ip on tga
        ipresult = self.getAllIPonTG(tgsession=self.dhcpclient,vlanNetwork=self.vlanbegin)
        self.step.genInfo("Get vlan ip from tga:%s" % ipresult)

        self.step.genStep("Verify IP address assignment is successful")
        tgInterface = 1
        self.verifyAssignment(tgsession=self.tgs[0], server=self.dhcprelayip, dhcprelayip=self.dhcprelayip, tgInterface=tgInterface)
        for i, server in enumerate(self.dhcpserver):
            vlan2 = self.vlanbegin + (i * ave)
            serversession = self.dhcpserver[i]
            j = 0
            vlanNetwork = vlan2
            if j < ave:
                tgInterface = "1.%s" % vlanNetwork
                vlanrelayip = self.dhcprelayip.replace("%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                     re.split(r'\.', self.dhcprelayip)[1],
                                                                     re.split(r'\.', self.dhcprelayip)[2]),
                                                       "%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                     vlanNetwork,
                                                                     re.split(r'\.', self.dhcprelayip)[2]))
                self.verifyAssignment(tgsession=self.tgs[0], server=serversession, dhcprelayip=vlanrelayip,
                                      tgInterface=tgInterface)
                j = j + 1
                vlanNetwork = vlanNetwork + 1

        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        # No flow from eth1(client) to lan0(server) ???????????????????????
        # self.verifyFlow1(self.sp1lan0, ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], ipresult[1], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], ipresult[2], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[-1], ipresult[-2], port1=67, port2=68, sp=self.sps[3], appExp='Bootp-dhcp')
        self.verifyFlow1(ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[3], appExp='Bootp-dhcp')
        self.step.genStep("Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        # Since the BOOTP packets are flooded from the appliance, there should not be any memory leak or high CPU spike seen
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def __enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=99):
        self.enableDHCPInterface(tg, interfaceNO, vlanId)

    def restoreDeployment(self):
        self.restoreTgVlan()
