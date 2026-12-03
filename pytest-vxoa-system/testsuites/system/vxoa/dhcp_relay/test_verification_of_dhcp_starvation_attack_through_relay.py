import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.dhcp_relay_6_compact_reg,
    pytest.mark.test_verification_of_dhcp_starvation_attack_through_relay
]
class TestDhcpRelayConfigTGWanem(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_41:Verification of DHCP starvation attack through the Relay agent
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.wm1_eth1, self.tgb_eth1, self.tgd_eth1]
        self.tgInterface = 1
        self.dhcprelay = self.spsessions[0]
        self.dhcprelayip = self.sp1lan0
        self.dhcpclient = self.tgs[0]
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.howmuch = 5  #not include default
        self.vlanbegin = int(re.split(r'\.', self.sp1lan0)[1])+1  # 13
        self.severvlan = True
        self.relayvlan = True
        self.clientvlan = True
        self.endIp = 30

    def test_verification_of_dhcp_starvation_attack_through_relay(self):
        self.systemVxoaDhcpRelayTemp1()

    def after(self):
        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        # self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        # self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')

        ave = int((self.howmuch + 1) / len(self.dhcpserver) + (self.howmuch + 1) % len(self.dhcpserver))
        ipindx=0
        for i, server in enumerate(self.dhcpserver):
            serversession = self.dhcpserver[i]
            jindex = 0
            while jindex < ave:
                self.verifyFlow1(serversession, self.ipresult[ipindx], port1=67, port2=68, sp=self.sps[0],
                                 appExp='Bootp-dhcp')
                ipindx += 1
                jindex += 1
        session = self.spsessions[0]
        tg = self.dhcpclient
        interfaceNO = self.tgInterface
        sessioninterface = "lan0"

        self.step.genStep("Simulate continuous DHCP request messages with the different MAC addresses at 20 requests per second. ")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 300 udp and port 67 and port 68 &" % sessioninterface)
        tg['tgsess'].execute('cd ~/dhtest-master')
        self.mac_list = ["00:0c:29:a2:42:8a", "00:0c:29:a2:42:8b", "00:0c:29:a2:42:8c", "00:0c:29:a2:42:8d",
                         "00:0c:29:a2:42:8e",
                         "00:0c:29:a2:42:9a", "00:0c:29:a2:23:9b", "00:0c:29:a2:42:9c", "00:0c:29:a2:42:9d",
                         "00:0c:29:a2:42:9e",
                         "00:0c:29:a2:42:7a", "00:0c:29:a2:42:7b", "00:0c:29:a2:42:7c", "00:0c:29:a2:42:7d",
                         "00:0c:29:a2:42:7e",
                         "00:0c:29:a2:42:6a", "00:0c:29:a2:42:6b", "00:0c:29:a2:42:6c", "00:0c:29:a2:23:6d",
                         "00:0c:29:a2:4a:6e"]
        list(map(lambda x: tg['tgsess'].execute('./dhtest -m %s -i eth1 -T 5 -V' % x), self.mac_list))
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        assert_true(self.discoverTag in messResult)
        tmp = self.dividePackage(messResult)
        flag_discover = 0
        flag_request = 0
        for info in tmp:
            # macaddress = re.findall(r'Client Ethernet Address: (.*) \(oui', info)[0]
            if self.beyond830:
                macaddress = re.findall(r'Client-Ethernet-Address (.*) \(oui', info)
            else:
                macaddress = re.findall(r'Client Ethernet Address: (.*) \(oui', info)
            if macaddress != []:
                if macaddress[0] in self.mac_list:
                    if self.discoverTag in info:
                        flag_discover += 1
                    if self.requesTag in info:
                        flag_request += 1
        assert_false(flag_discover < 20)
        assert_equal(flag_request, 0)

        self.step.genStep(
            "Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        # Since the BOOTP packets are flooded from the appliance, there should not be any memory leak or high CPU spike seen
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def restoreDeployment(self):
        self.step.genStep("Remove virtual MAC addresses files.")
        tg = self.dhcpclient
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        list(map(lambda x: tg['tgsess'].execute('rm -rf %s' % x), self.mac_list))