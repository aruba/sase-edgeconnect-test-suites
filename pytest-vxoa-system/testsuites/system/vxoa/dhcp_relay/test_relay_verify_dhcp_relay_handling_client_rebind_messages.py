import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_relay_verify_relay_handing_client_rebind_message
]
class TestRelayVerifyDhcpRelayHandingClientRebindMessage(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_16: Verification of DHCP Relay handling client rebind messages
    author: shchen
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.wm1_eth1, self.tgb_eth1, self.tgd_eth1]
        self.tgInterface = 1
        self.lease_time = 60
        self.dhcprelayip = self.sp1lan0
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.howmuch = 2  # not include default
        self.vlanbegin = int(re.split(r'\.', self.dhcprelayip)[1]) + 1  # 13
        self.dhcpclient = self.tgs[0]

    def test_relay_verify_relay_handing_client_rebind_message(self):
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
                self.enableDHCPInterface(tg=self.dhcpclient, interfaceNO=1, vlanId=vlanNetwork)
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
            self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, [self.dhcpserver[i]], self.policy[0],
                                enabled=True, session=self.sps[0])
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
            self.configDHCPserveronwanem2(configFromIp=self.tga_eth1, configRouter=self.dhcprelayip,
                                          wanemsession=wanemsession, wanemnetw=self.dhcpserver[i],
                                          endIp=230, configvlan=True, vlanNetwork=vlan1, vlannum=ave)
        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient,
                                            interfaceNO=self.tgInterface, sessioninterface="lan0")
        tga_mac_addr = self.getMacAddress(tg=self.dhcpclient, interface='1')
        self.step.genInfo("Sleep 20s")
        time.sleep(20)
        # Verify all vlan get ip on tga
        ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
        self.step.genInfo("Get vlan ip from tga:%s" % ipresult)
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
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[1], ipresult[1], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        self.verifyFlow1(ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[3], appExp='Bootp-dhcp')

        self.step.genStep("Shut the DHCP Servers, Verify that DHCP Relay generates DHCP Requests to the Server.")
        self.stopDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        self.stopDHCPServer(self.tgs[3]['tgsess'])
        messResult = self.verifyDHCPpackage1(session=self.spsessions[0], tg=self.dhcpclient,interfaceNO=self.tgInterface, sessioninterface="lan0")
        # tga_mac_addr = self.getMacAddress(tg=self.dhcpclient, interface='1')
        devided = self.dividePackage(messResult)
        self.step.genInfo("devided:%s" % devided)
        assert_true(self.requesTag in messResult)

        self.step.genStep("Start the DHCP Servers")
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
            self.configDHCPserveronwanem2(configFromIp=self.tga_eth1, configRouter=self.dhcprelayip,
                                          wanemsession=wanemsession, wanemnetw=self.dhcpserver[i],
                                          endIp=230, configvlan=True, vlanNetwork=vlan1, vlannum=ave)
        self.step.genStep("Sleep 60s")
        time.sleep(60)
        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient,
                                            interfaceNO=self.tgInterface, sessioninterface="lan0")
        # tga_mac_addr = self.getMacAddress(tg=self.dhcpclient, interface='1')
        # Verify all vlan get ip on tga
        # ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
        # self.step.genInfo("Get vlan ip from tga:%s" % ipresult)
        devided = self.dividePackage(messResult)
        assert_true(self.requesTag in messResult)
        assert_true(self.ackTag in messResult)
        # self.step.genInfo("devided:%s" % devided)
        # flag = 0
        # for info in devided:
        #     if self.requesTag in info:
        #         for ipaddr in ipresult:
        #             if ipaddr in info and tga_mac_addr in info:
        #                 flag += 1
        # self.step.genInfo(flag)
        # assert_true(flag > 1)
        # self.step.genStep("Verify IP address assignment is successful again")
        # i = 0
        # for i, server in enumerate(self.dhcpserver):
        #     vlan2 = self.vlanbegin - 1 + (i * 1)
        #     serversession = self.dhcpserver[i]
        #     j = 0
        #     vlanNetwork = vlan2
        #     if j < ave:
        #         tgInterface = "1.%s" % vlanNetwork
        #         if vlanNetwork == self.vlanbegin - 1:
        #             tgInterface = "1"
        #         vlanrelayip = self.dhcprelayip.replace("%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
        #                                                              re.split(r'\.', self.dhcprelayip)[1],
        #                                                              re.split(r'\.', self.dhcprelayip)[2]),
        #                                                "%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
        #                                                              vlanNetwork,
        #                                                              re.split(r'\.', self.dhcprelayip)[2]))
        #         self.verifyAssignment(tgsession=self.tgs[0], server=serversession, dhcprelayip=vlanrelayip,
        #                               tgInterface=tgInterface)
        #         j = j + 1
        #         vlanNetwork = vlanNetwork + 1

        self.step.genStep("Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def verifyDHCPpackage1(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP Relay functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 300 udp and port 67 and port 68 &" % sessioninterface)
        self.configDHCPclient(tg, interfaceNO)
        restart_result = tg['tgsess'].execute("service network restart")
        #self.step.genInfo("restart_result:%s" % restart_result)
        if "[FAILED]" in restart_result:
            tg['tgsess'].execute("reboot")
            self.step.genInfo("Wait 60s, reboot %s" % tg['name'])
            time.sleep(60)
            self.tgs = createSpecificTgInfos(["offshore6-tga1", "offshore6-tgb1", "offshore6-tgc1", "offshore6-tgd1"],
                                             params_match_rule='full')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        assert_true(self.requesTag in messResult)
        return messResult