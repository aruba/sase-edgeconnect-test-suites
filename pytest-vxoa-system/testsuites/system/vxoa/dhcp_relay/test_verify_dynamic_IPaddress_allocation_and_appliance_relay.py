import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systest_dhcp,
    pytest.mark.dhcp_relay,
    pytest.mark.test_verify_dynamic_IPaddress_allocation_and_appliance_relay
]
class TestVerifyLanDhcpRelayConfiguration(SystemVxoaDhcpRelayTemp,TestCase):
    """
    dhcp-relay_05:Verification of dynamic IP address allocation of DHCP Client through the DHCP Relay configured on appliance
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tb_para["WANEM_DPIP2"]]
        self.relayIp = self.tb_para["ecvb-lan0-ip"]
        self.tgaEth1OriConfig = self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=1)
        self.tgaEth2OriConfig = self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=2)
        self.tgbEth1OriConfig = self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=1)
        self.tgbEth2OriConfig = self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=2)

    def test_verify_dynamic_IPaddress_allocation_and_appliance_relay(self):
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()
        self.configDHCPserveronwanem2(configFromIp=self.tb_para["TG2_DPIP"], configRouter=self.tb_para["ecvb-lan0-ip"],
                                      wanemsession=self.wanemsession, wanemnetw=self.dhcpserver[0])
        self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")

        self.step.genStep("Verify 'bootp' flow")
        self.verifyFlow(self.tb_para["SP2_APPIP"], self.tb_para["WANEM_DPIP2"], self.passthrough)
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        tgb_eth1Ip = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]['tgsess'])
        self.verifyFlow1(tgb_eth1Ip, self.tb_para["WANEM_DPIP2"], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')

        self.step.genStep("With Mgmt route entry, the DHCP Relay should successfully send the DHCP messages to Server across the tunnel and the IP address allocation should be successful")
        self.beforeRepeatOnTga()

        self.step.genInfo("Config DHCP Server on tga.")
        self.dhcpserver = [self.tb_para["TG1_DPIP"]]
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[1])
        self.configDHCPserveronwanem2(configFromIp=self.tb_para["ecvb-lan0-ip"], configRouter=self.tb_para["ecvb-lan0-ip"],
                                      wanemsession=self.tgs[0]['tgsess'], wanemnetw=self.tb_para["TG1_DPIP"])
        #self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=1, sessioninterface="lan0")
        self.configDHCPclient(tg=self.tgs[1], interfaceNO=1)
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        tgb_eth1Ip = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]['tgsess'])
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
        """
        self.step.genStep("Verify expiry of 75% of lease timer, DHCP Client tries to renew the lease period.")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 20 udp and port 67 and port 68 &" % sessioninterface)
        sleeptime = int(self.lease_time)
        time.sleep(sleeptime)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        assert_true(self.discoverTag not in messResult)
        assert_true(self.offerTag not in messResult)
        assert_true(self.requesTag in messResult)
        assert_true(self.ackTag in messResult)
        applianceShellToCli(session)
        """

    def restoreDeployment(self):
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
        self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=1, tgConfig=self.tgaEth1OriConfig, getConfig=False)
        config_result = self.tgs[0]['tgsess'].execute("ifconfig eth1")
        assert_true(self.tb_para['TG1_DPIP'] in config_result)
        self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=2, tgConfig=self.tgaEth2OriConfig, getConfig=False)
        config_result = self.tgs[0]['tgsess'].execute("ifconfig eth2")
        assert_true(self.tb_para['TG3_DPIP'] in config_result)
        self.tgs[0]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_1327') + " dev eth1"))

        #Restore tgb
        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=eth2")
        ifcfg_eth_content_new.append("HWADDR=00:0c:29:e4:b2:2a")
        ifcfg_eth_content_new.append("BOOTPROTO=static")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1340')))
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=2, tgConfig=ifcfg_eth_content_new, getConfig=False)
        config_result = self.tgs[1]['tgsess'].execute("ifconfig eth2")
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
        self.tgs[1]['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_1332') + " dev eth1"))

