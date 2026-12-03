import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.dhcp_relay_6_compact_reg,
    pytest.mark.test_relay_verify_dhcp_behaviour_when_multiple_clients_on_the_configured_relay_request_ipaddress
]
class TestDhcpBehaviourWhenMultipleClientOnTheConfiguredRelayRequestIpAddress(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_13:Verify DHCP Relay behaviour when multiple clients on the configured Relay request IP addresses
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

    def test_relay_verify_dhcp_behaviour_when_multiple_clients_on_the_configured_relay_request_ipaddress(self):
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
        while i < self.howmuch + 1:
            if i < self.howmuch:
                # Config VLAN on tga
                self.dhcpclient['tgsess'].execute("ifdown eth1")
                self.__enableDHCPInterface(tg=self.dhcpclient, interfaceNO=1, vlanId=vlanNetwork)
                # Config relay on ECVA
                vlanrelayip = self.dhcprelayip.replace("%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                     re.split(r'\.', self.dhcprelayip)[1],
                                                                     re.split(r'\.', self.dhcprelayip)[2]),
                                                       "%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                     vlanNetwork,
                                                                     re.split(r'\.', self.dhcprelayip)[2]))
                command = ["system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s" % (vlanrelayip, vlanNetwork)]
                list(map(lambda x: self.spsessions[0].execute(x), command))
            # Config DHCP Relay on SP1
            self.subinterfaceNO = i
            # self.subinterfaceNO=0 is lan0, =1+ is vlan begin
            self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, [self.dhcpserver[i]], self.policy[0], enabled=True, session=self.sps[0])
            i = i + 1
            vlanNetwork = vlanNetwork + 1
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])

        # Config server on wanem,tgb,tgd
        ave = self.howmuch + 1
        vlan1 = self.vlanbegin - 1  # include lan0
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
            self.configDHCPserveronwanem2(configFromIp=self.tga_eth1, configRouter=self.dhcprelayip, wanemsession=wanemsession, wanemnetw=self.dhcpserver[i], endIp=230, configvlan=True, vlanNetwork=vlan1, vlannum=ave)

        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient, interfaceNO=self.tgInterface, sessioninterface="lan0")
        self.step.genStep("Get all vlan mac address. ")
        i = 0
        for i, server in enumerate(self.dhcpserver):
            vlan3 = self.vlanbegin - 1 + (i * 1)
            j = 0
            vlanNetwork = vlan3
            if j < ave:
                tgInterface = "1.%s" % vlanNetwork
                if vlanNetwork == self.vlanbegin - 1:
                    tgInterface = "1"
                tga_mac_addr = self.getMacAddress(tg=self.dhcpclient, interface=tgInterface)

                j = j + 1
                vlanNetwork = vlanNetwork + 1
        self.step.genInfo("Mac address:%s" % tga_mac_addr)

        # Verify all vlan get ip on tga
        ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
        self.step.genInfo("Get vlan ip from tga:%s" % ipresult)

        # More than one Request message with varying MAC address is received
        devided = self.dividePackage(messResult)
        self.step.genInfo("devided:%s" % devided)
        flag = 0
        for info in devided:
            if self.requesTag in info:
                for ipaddr in ipresult:
                    if ipaddr in info and tga_mac_addr in info:
                        flag += 1
        self.step.genInfo(flag)
        assert_true(flag > 1)

        self.step.genStep("Verify IP address assignment is successful")
        i = 0
        for i, server in enumerate(self.dhcpserver):
            vlan2 = self.vlanbegin - 1 + (i * 1)
            serversession = self.dhcpserver[i]
            j = 0
            vlanNetwork = vlan2
            if j < ave:
                tgInterface = "1.%s" % vlanNetwork
                if vlanNetwork == self.vlanbegin - 1:
                    tgInterface = "1"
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
        self.verifyFlow1(self.dhcpserver[0], ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[1], ipresult[1], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        self.verifyFlow1(ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[3], appExp='Bootp-dhcp')

        self.step.genStep("Initiate release/renew messages from the LAN clients and verify the DHCP Relay behaviour.")
        self.tgs[0]['tgsess'].execute("reboot")
        self.step.genInfo("Wait 60s, reboot %s" % self.tgs[0]['name'])
        time.sleep(60)
        self.tgs = createSpecificTgInfos(["offshore6-tga1"], params_match_rule='full')

        self.step.genStep("Verify dhcp relay renew successful")
        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient,
                                            interfaceNO=self.tgInterface, sessioninterface="lan0")
        tga_mac_addr = self.getMacAddress(tg=self.dhcpclient, interface='1')
        # Verify all vlan get ip on tga
        ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
        self.step.genInfo("Get vlan ip from tga:%s" % ipresult)

        # More than one Discover message with the same Client MAC address is received
        devided = self.dividePackage(messResult)
        self.step.genInfo("devided:%s" % devided)
        flag = 0
        for info in devided:
            if self.requesTag in info:
                for ipaddr in ipresult:
                    if ipaddr in info and tga_mac_addr in info:
                        flag += 1
        self.step.genInfo(flag)
        assert_true(flag > 1)

    def __enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=99):
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
        # self.step.genInfo("Enable dhcp on interface!")
        # self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                if vlanId != 0 and "DEVICE=" in line.upper():
                    ifcfg_eth_content_new.append("%s.%d" % (line.strip(), vlanId))
                    if vlanId == 13 and "HWADDR=" in line.upper():
                        ifcfg_eth_content_new.append("00:0c:29:c4:de:22")
                    else:
                        ifcfg_eth_content_new.append("00:0c:29:c4:de:23")
                else:
                    ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        ifcfg_eth_content_new.append("VLAN=yes")
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d.%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO, vlanId))

    # def restoreDeployment(self):
    #     self.restoreTgVlan()
    #
    # def tearDown(self):
    #     try:
    #         self.step.genStep('Restore settings.')
    #         self.gmsrest.removeApplyOverlay()
    #         self.gmsrest.delOverlays()
    #         deleteTunnel(self.spsessions)
    #         self.step.genInfo("Restore deployment for appliance.")
    #         self.removeMGMTRouteOnAppliance()
    #         self.subinterfaceNO = 0
    #         self.restoreDHCPConfiguration(configvlan=True, vlansp=self.sps[0])
    #         self.restoreInterfaces(self.spsessions, self.sps)
    #         self.restoreDeployment()
    #         self.retoreTGConfig(restore=True)
    #         self.stopDHCPServer(self.wanemsession)
    #         # Restore ip route on wanem1
    #         self.wanemsession.execute("service network restart")
    #         self.stopDHCPServer(self.tgs[0]['tgsess'])
    #         self.stopDHCPServer(self.tgs[1]['tgsess'])
    #         self.stopDHCPServer(self.tgs[3]['tgsess'])
    #         map(lambda x: x.close(), self.spsessions)
    #         clearAllTgInfos(self.tgs)
    #         closeWanemCliSession(self.wanemsession)
    #     except Exception as e:
    #         self.step.genWarning("Exception: %s" % e)