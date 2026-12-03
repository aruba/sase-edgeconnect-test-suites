import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_verify_dhcp_client_functionality_with_linux
]
class TestDhcpClientFunctionalityWithLinux(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49901:Verification of DHCP Client functionality with Linux DHCP Server
    author: Roxanne
    topology
       [ecva]----------[wanem1]---------[tgb]
       client          relay            server

    """
    def init(self):
        self.tgb_eth3 = "%s20" % (re.findall(r'.*\.', self.vxb_wan0)[0])
        self.vxb_wan0_subnet = "%s0" % (re.findall(r'.*\.', self.vxb_wan0)[0])

    def test_verify_dhcp_client_functionality_with_linux(self):
        self.setupDHCPRelay()

        # ifup tgb-eth3
        # change eth3 ip address
        self.tgb['tgsess'].execute("ip route delete %s/24 via %s dev eth1" % (self.vxb_wan0_subnet, self.tb_para["ecvb-lan0-ip"]))
        self.tgb['tgsess'].execute("ifconfig eth3 %s/24" % self.tgb_eth3)
        self.setupDHCPServer(self.tgb["tgsess"], self.vxb_wan0, self.vxb_wan0_vlan, self.vxa_wan0, self.vxa_wan0_vlan)

        self.step.genStep("Verify IP allocation on vxa wan0")
        self.verifyIPAllocation(self.spsessions[0], 'wan0', self.vxa_wan0)

    def setupDHCPRelay(self):
        #cat /etc/sysconfig/dhcrelay
        #DHCRELAYARGS="-4 <redacted-ip>"
        self.wanemsessions[0].execute('service dhcrelay restart')

    def stopDHCPRelay(self):
        self.wanemsessions[0].execute('service dhcrelay stop')

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.tgb['tgsess'].execute("ifdown eth3")
            self.tgb['tgsess'].execute("ip route delete %s/24 via %s dev eth1" % (self.vxb_wan0_subnet, self.tb_para["ecvb-lan0-ip"]))
            self.restoreInterfaces(self.spsessions, self.sps)
            self.stopDHCPServer(self.tgb["tgsess"])
            self.stopDHCPRelay()
            self.removeMGMTRouteOnAppliance()
            list(map(lambda x: x.close(), self.spsessions))
            list(map(lambda x: x.close(), self.wanemsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)