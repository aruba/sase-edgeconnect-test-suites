import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.dhcp_relay_6_compact_reg,
    pytest.mark.test_memory_leaks_cpu_spikes_when_server_relay_configurations_modified_during_traffic_conditions
]
class TestDhcpRelayServerConfigOnAppliance(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_52:Verification of memory leaks and CPU spikes when DHCP Server and Relay configurations are modified on run time during traffic conditions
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

    def test_memory_leaks_cpu_spikes_when_server_relay_configurations_modified_during_traffic_conditions(self):
        self.systemVxoaDhcpRelayTemp1()
        self.step.genStep(
            "Verify that renew requests are hindered and there is very little traffic outage during the IP renewal and traffic should resume. There should not be any high CPU usage & memory leaks")
        aaa = self.getTopMess(session=self.spsessions[0])
        a = ' '.join(aaa[0].split())
        self.step.genInfo(a)
        if self.beyond830:
            restcpu = re.findall(r'ni, (.*) id', a)[0]
            a1 = ' '.join(aaa[1].split())
            restmem = re.findall(r'total, (.*) free', a1)[0]
        else:
            restcpu = re.findall(r'ni, (.*)%id', a)[0]
            a1 = ' '.join(aaa[1].split())
            restmem = re.findall(r'used, (.*)k free,', a1)[0]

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

        bbb = self.getTopMess(session=self.spsessions[0])
        b = ' '.join(bbb[0].split())
        self.step.genInfo(b)
        if self.beyond830:
            restcpu1 = re.findall(r'ni, (.*) id', b)[0]
            b1 = ' '.join(bbb[1].split())
            restmem1 = re.findall(r'total, (.*) free', b1)[0]
        else:
            restcpu1 = re.findall(r'ni, (.*)%id', b)[0]
            b1 = ' '.join(bbb[1].split())
            restmem1 = re.findall(r'used, (.*)k free,', b1)[0]
        assert_true(float(restcpu1) - float(restcpu) < 5)
        assert_true(float(restmem1) - float(restmem) < 100)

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

        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[2], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[1], self.ipresult[3], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[1], self.ipresult[4], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')

        # Since the BOOTP packets are flooded from the appliance, there should not be any memory leak or high CPU spike seen
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def teardownBefore(self):
        self.dhcpserver = [self.tgb_eth1, self.tgd_eth1]
        self.subinterfaceNO = 0
