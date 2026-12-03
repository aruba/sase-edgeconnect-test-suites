import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.dhcp_relay_6_compact_reg,
    pytest.mark.test_verify_relay_server_config_on_appliance_interface
]
class TestDhcpRelayServerConfigOnAppliance(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_22:Verification of DHCP Relay and DHCP Server configured on LAN interfaces of appliance
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tgb_eth1, self.tgd_eth1]  # offshore8:self.wm1_eth1,self.tgb_eth1
        self.tgInterface = 1
        self.dhcprelayip = self.sp1lan0
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.howmuch = 5  # not include default
        self.vlanbegin = int(re.split(r'\.', self.dhcprelayip)[1]) + 1  # 13
        self.dhcpclient = self.tgs[0]
        self.severvlan = True
        self.relayvlan = True
        self.clientvlan = True
        self.dhcprelay = self.spsessions[0]

    def test_verify_relay_server_config_on_appliance_interface(self):
        """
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
            map(lambda x: self.spsessions[0].execute(x), command)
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
        """
        self.systemVxoaDhcpRelayTemp1()
        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        # No flow from eth1(client) to lan0(server) ???????????????????????
        # self.verifyFlow1(self.sp1lan0, ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[1], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[2], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[-1], self.ipresult[-2], port1=67, port2=68, sp=self.sps[3], appExp='Bootp-dhcp')
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[3], appExp='Bootp-dhcp')

        self.step.genStep("Config DHCP Server on LAN0.21 of ECVA with Relay configured on LAN0 and LAN0.22 interface")
        self.serverVXOA = True
        self.subinterfaceNO = 1   # Lan0.21
        self.dhcprelayip = self.dhcprelayip.replace(self.dhcprelayip.split('.')[1], str(self.vlanbegin))
        self.dhcpserver = [self.sps[0]]
        self.configServer()

        self.dhcpserver = [self.tgb_eth1, self.tgd_eth1]

        # Verify all vlan get ip on tga
        self.dhcpclient['tgsess'].execute("service network restart")
        time.sleep(10)
        self.ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
        self.step.genInfo("Get vlan ip from tga:%s" % self.ipresult)

        ave = int((self.howmuch + 1) / len(self.dhcpserver) + (self.howmuch + 1) % len(self.dhcpserver))
        for i, server in enumerate(self.dhcpserver):
            vlan2 = self.vlanbegin + (i * ave)
            serversession = self.dhcpserver[i]
            j = 0
            vlanNetwork = vlan2
            if j < ave:
                tgInterface = "1.%s" % vlanNetwork
                vlanrelayip = self.dhcprelayip.replace("10.%s.164" % re.split(r'\.', self.dhcprelayip)[1],
                                                       "10.%s.164" % vlanNetwork)
                if vlanNetwork == self.vlanbegin:
                    serversession = self.dhcprelayip

                self.verifyAssignment(tgsession=self.tgs[0], server=serversession, dhcprelayip=vlanrelayip,
                                      tgInterface=tgInterface)
                j = j + 1
                vlanNetwork = vlanNetwork + 1

        """
        self.restoreDHCPConfiguration()
        self.interfaceNO = 0
        self.tgInterface = 1

        self.step.genInfo("Config relay on vlan...")
        i = 0
        vlanNetwork = self.vlanbegin
        self.subinterfaceNO = 0
        # Add lan0 server
        if self.dhcpserver[0] == self.tgd_eth1:
            wanemsession = self.tgs[3]['tgsess']
        elif self.dhcpserver[0] == self.tgb_eth1:
            wanemsession = self.tgs[1]['tgsess']
        elif self.dhcpserver[0] == self.wm1_eth1:
            wanemsession = self.wanemsession
        elif self.dhcpserver[0] == self.tga_eth1:
            wanemsession = self.tgs[0]['tgsess']
        straaa = wanemsession.execute("cat /etc/dhcp/dhcpd.conf")
        self.step.genInfo("Get:%s" % straaa)
        configFromIp = self.tga_eth1
        endIp = 230
        configRouter = self.dhcprelayip
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip=configFromIp, endIp=endIp, router=configRouter)
        ccc = [
            "subnet %s netmask %s {\nrange %s %s;\noption subnet-mask %s;\noption broadcast-address %s;\noption routers %s;\noption domain-name-servers %s;\noption ntp-servers %s;\ndefault-lease-time %s;\nmax-lease-time %s;\n}\n"
            % (dhcpConfiguration['dhcp_subnet'], dhcpConfiguration['dhcp_netmask'],
               dhcpConfiguration['dhcp_range_from'], dhcpConfiguration['dhcp_range_to'],
               dhcpConfiguration['dhcp_subnet_mask'], dhcpConfiguration['dhcp_boardcast'],
               dhcpConfiguration['dhcp_router'], dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
               self.lease_time, self.lease_time)]
        self.step.genInfo("ccc:%s" % ccc)
        straaa = straaa + str(ccc[0])

        configure_content = (
                "%s" % straaa
        )
        self.step.genInfo("Modify:%s" % configure_content)
        wanemsession.execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        wanemsession.execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        wanemsession.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        wanemsession.execute("service dhcpd restart")

        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True, session=self.sps[0])
        while i < self.howmuch:
            # Config 50 DHCP Relay
            self.subinterfaceNO = i + 1
            if i == 0:
                vlanip = self.dhcprelayip.replace("%s.%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                   re.split(r'\.', self.dhcprelayip)[1],
                                                                   re.split(r'\.', self.dhcprelayip)[2],
                                                                   re.split(r'\.', self.dhcprelayip)[3]),
                                                  "%s.%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                   vlanNetwork,
                                                                   re.split(r'\.', self.dhcprelayip)[2],
                                                                   str(10)))
                subneta = '.'.join(re.split(r'\.', vlanip)[0:3])
                self.setupDHCPServerSP(self.interfaceNO, subinterfaceNO=self.subinterfaceNO, serversubnet="%s.0/24" % subneta,
                                       startip="%s.30" % subneta,
                                       endip="%s.230" % subneta, servergw=[vlanip], session=self.sps[0])
            else:
                # self.subinterfaceNO=0 is lan0, =1+ is vlan begin
                self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,
                                    session=self.sps[0])
            i = i+1
            vlanNetwork = vlanNetwork+1
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])

        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.dhcpclient, interfaceNO=self.tgInterface,
                                            sessioninterface="lan0")
        # Verify all vlan get ip on tga
        ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
        self.step.genInfo("Get vlan ip from tga:%s" % ipresult)

        self.step.genStep("Verify IP address assignment is successful")
        # Verify eth1
        tgInterface = 1
        self.verifyAssignment(tgsession=self.tgs[0], server=self.dhcpserver[0], dhcprelayip=self.dhcprelayip, tgInterface=tgInterface)
        ave = int((self.howmuch + 1) / len(self.dhcpserver) + (self.howmuch + 1) % len(self.dhcpserver))
        # Verify vlan
        for i, server in enumerate(self.dhcpserver):
            vlan2 = self.vlanbegin + (i * ave)
            serversession = ""  # self.dhcpserver[i]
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
                if vlanNetwork == self.vlanbegin:
                    serversession = vlanrelayip
                else:
                    serversession = self.dhcpserver[i]
                self.verifyAssignment(tgsession=self.tgs[0], server=serversession, dhcprelayip=vlanrelayip, tgInterface=tgInterface)
        """
        self.step.genStep("Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        # Since the BOOTP packets are flooded from the appliance, there should not be any memory leak or high CPU spike seen
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    """
    def __enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=99):
        self.enableDHCPInterface(tg, interfaceNO, vlanId)

    def restoreDeployment(self):
        self.restoreTgVlan()
    """
