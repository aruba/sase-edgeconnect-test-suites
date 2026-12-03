import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp,
    pytest.mark.dhcp_relay,
    pytest.mark.test_verify_Relay_agent_AgentCircuitID_in_Option82_of_requests
]
class TestDhcpRelayAgentCircuitID(SystemVxoaDhcpRelayTemp, TestCase):
    """
    dhcp-relay_07:Verification of the "Agent Circuit ID" field in "Option 82" of the DHCP requests sent from the appliance
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tb_para["WANEM_DPIP2"]]
        self.tgInterface = 1
        self.dhcprelayip = self.tb_para["ecvb-lan0-ip"]

    def test_verify_Relay_agent_AgentCircuitID_in_Option82_of_requests(self):
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()
        self.configDHCPserveronwanem2(configFromIp=self.tb_para["TG2_DPIP"], configRouter=self.dhcprelayip,
                                      wanemsession=self.wanemsession, wanemnetw=self.tb_para["WANEM_DPIP2"])
        self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=self.tgInterface, sessioninterface="lan0")
        self.step.genStep("2.Initiate DHCP Discover request")
        tgConfig = []
        self.step.genStep("Get tgb MAC address.")
        ifcfg_eth_content = self.tgs[1]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % self.tgInterface)
        # self.step.genInfo(ifcfg_eth_content)
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper():
                line = re.findall(r'HWADDR=(.*)', line)
                tgConfig.append(line)
        self.step.genInfo(str(tgConfig[0][0]))
        self.wanemsession.execute("tcpdump -i eth2 -s 0 -w ~/111target.cap udp &")
        self.tgs[1]['tgsess'].execute('cd dhtest-master')
        response = self.tgs[1]['tgsess'].execute('./dhtest -m %s -i eth1 -V' % str(tgConfig[0][0]))
        self.step.genInfo("From SPB lan0:%s" % response)
        time.sleep(5)
        self.wanemsession.execute("killall tcpdump")
        self.wanemsession.execute("cd ~")
        self.wanemsession.execute("ls")
        wanem1Eth2tmp=self.wanemsession.execute("tcpdump -r 111target.cap -vvv")
        wanem1Eth2Result = self.dividePackage(wanem1Eth2tmp)
        self.step.genInfo("From wanem1 eth2:%s" % wanem1Eth2Result)
        #a.DHCP Relay receives the Discover message from tgd and generates a DHCP Discover message to the Server.
        #b.The 'ascii' value of the LAN host name 'lan0' is sent as 'Agent circuit ID' field in the sub-option of Agent Information Option(82)
        assert_true("DHCP discover sent	 - Client MAC : %s" % str(tgConfig[0][0]) in response)
        assert_true("DHCP offer received" in response)
        flag = 0
        for aaa in wanem1Eth2Result:
            if "DHCP-Message Option 53, length 1: Discover" in aaa:
                assert_true("Gateway-IP %s" % self.dhcprelayip in aaa)
                assert_true("Request from %s" % str(tgConfig[0][0]) in aaa)
                assert_true("Circuit-ID SubOption 1, length 4: lan%s"%self.interfaceNO in aaa)
                flag = 1
            else:
                pass
        assert_equal(flag, 1)
        #c.	The LAN client should receive the IP address assignment successfully
        getIP = re.findall(r"DHCP offered IP from server - (.*)\r", response)
        tgb_eth1Ip = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]['tgsess'])
        assert_equal(getIP[0], tgb_eth1Ip)
        self.step.genStep("3.Verify 'bootp' flow")
        self.step.genInfo("Wait 60s...")
        time.sleep(60)
        self.verifyFlow1(tgb_eth1Ip, self.tb_para["WANEM_DPIP2"], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')

        self.step.genStep("4.Repeat the test with DHCP Server tga-eth1 connected to LAN0 of 'ECVA' reachable via tunnel interface")
        self.beforeRepeatOnTga()
        self.dhcpserver = [self.tb_para["TG1_DPIP"]]
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()
        self.configDHCPserveronwanem2(configFromIp=self.tb_para["ecvb-lan0-ip"],configRouter=self.dhcprelayip,
                                      wanemsession=self.tgs[0]['tgsess'], wanemnetw=self.tb_para["TG1_DPIP"])
        self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=self.tgInterface,
                               sessioninterface="lan0")
        self.step.genStep("4-2.Initiate DHCP Discover request")
        tgConfig = []
        self.step.genStep("Get tgb MAC address.")
        ifcfg_eth_content = self.tgs[1]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % self.tgInterface)
        # self.step.genInfo(ifcfg_eth_content)
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper():
                line = re.findall(r'HWADDR=(.*)', line)
                tgConfig.append(line)
        self.step.genInfo(str(tgConfig[0][0]))
        #self.tgs[0]['tgsess'].execute("tcpdump -i eth1 -s 0 -w ~/111target.cap udp &")
        self.wanemsession.execute("tcpdump -i eth2 -s 0 -w ~/111target.cap udp &")
        self.tgs[1]['tgsess'].execute('cd dhtest-master')
        response = self.tgs[1]['tgsess'].execute('./dhtest -m %s -i eth1 -V' % str(tgConfig[0][0]))
        self.step.genInfo("From SPB lan0:%s" % response)
        time.sleep(5)
        self.wanemsession.execute("killall tcpdump")
        self.wanemsession.execute("cd ~")
        self.wanemsession.execute("ls")
        #self.tgs[0]['tgsess'].execute("killall tcpdump")
        wanem1Eth2Result = self.dividePackage(self.wanemsession.execute("tcpdump -r 111target.cap -vvv"))
        self.step.genInfo("From wanem1 eth2:%s" % wanem1Eth2Result)
        # a.DHCP Relay receives the Discover message from tgd and generates a DHCP Discover message to the Server.
        # b.The 'ascii' value of the LAN host name 'lan0' is sent as 'Agent circuit ID' field in the sub-option of Agent Information Option(82)
        assert_true("DHCP offer received" in response)
        flag = 0
        for aaa in wanem1Eth2Result:
            if "DHCP-Message Option 53, length 1: Discover" in aaa:
                assert_true("Gateway-IP %s" % self.dhcprelayip in aaa)
                assert_true("Request from %s" % str(tgConfig[0][0]) in aaa)
                assert_true("Circuit-ID SubOption 1, length 4: lan%s" % self.interfaceNO in aaa)
                flag = 1
            else:
                pass
        assert_equal(flag, 1)
        # c.	The LAN client should receive the IP address assignment successfully
        getIP = re.findall(r"DHCP offered IP from server - (.*)\r", response)
        tgb_eth1Ip = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]['tgsess'])
        assert_equal(getIP[0], tgb_eth1Ip)
        self.step.genStep("4-3.Verify 'bootp' flow")
        self.step.genInfo("Wait 60s...")
        time.sleep(60)
        self.verifyFlow1(tgb_eth1Ip, self.tb_para["TG1_DPIP"], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')

    def verifyDHCPpackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP Relay functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        self.configDHCPclient(tg, interfaceNO)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        assert_true(self.discoverTag in messResult)
        assert_true(self.offerTag in messResult)
        assert_true(self.requesTag in messResult)
        assert_true(self.ackTag in messResult)
        applianceShellToCli(session)

    def restoreDeployment(self):
        self.step.genStep("Restore tgb")
        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=eth2")
        ifcfg_eth_content_new.append("HWADDR=00:0c:29:e4:b2:2a")
        ifcfg_eth_content_new.append("BOOTPROTO=static")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1340')))
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        self.step.genInfo(ifcfg_eth_content_new)
        self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=2, tgConfig=ifcfg_eth_content_new, getConfig=False)
        config_result = self.tgs[1]['tgsess'].execute("ifconfig eth2")
        self.step.genInfo(config_result)
        assert_true(self.tb_para['TG4_DPIP'] in config_result)

        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=eth1")
        ifcfg_eth_content_new.append("HWADDR=00:0c:29:e4:b2:20")
        ifcfg_eth_content_new.append("BOOTPROTO=static")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1333')))
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=1, tgConfig=ifcfg_eth_content_new, getConfig=False)
        config_result = self.tgs[1]['tgsess'].execute("ifconfig eth1")
        assert_true(self.tb_para['TG2_DPIP'] in config_result)
        self.step.genInfo(config_result)
        self.tgs[1]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_1332') + " dev eth1"))

        # Restore tga
        ifcfga_eth_content_new = []
        ifcfga_eth_content_new.append("TYPE=Ethernet")
        ifcfga_eth_content_new.append("DEVICE=eth1")
        ifcfga_eth_content_new.append("HWADDR=00:0c:29:25:72:7b")
        ifcfga_eth_content_new.append("BOOTPROTO=static")
        ifcfga_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfga_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1328')))
        ifcfga_eth_content_new.append("ONBOOT=yes")
        ifcfga_eth_content_new.append("IPV6INIT=no")
        self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=1, tgConfig=ifcfga_eth_content_new, getConfig=False)
        config_result = self.tgs[0]['tgsess'].execute("ifconfig eth1")
        assert_true(self.tb_para['TG1_DPIP'] in config_result)
