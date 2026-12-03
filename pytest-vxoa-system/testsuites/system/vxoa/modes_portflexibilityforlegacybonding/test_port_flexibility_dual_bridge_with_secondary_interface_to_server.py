import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_2,
    pytest.mark.TestPortFlexibilityDualBridgeWithSecondaryInterfaceToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityDualBridgeWithSecondaryInterfaceToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3427:Change from Dual Bridge with Secondary Interface to Server
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'server'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - dual bridge with secondary interface.")
        ip1 = self.tgs[0]['app_ip']
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip1_sec = "%s%s" % (re.findall(r'.*\.', ip1)[0], int(re.findall(r'\d+$', ip1)[0])+1)
        ip2 = self.tb_para['SP11_APPIP']
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        ip2_sec = "%s%s" % (re.findall(r'.*\.', ip2)[0], int(re.findall(r'\d+$', ip2)[0])+1)
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s" % (ip1, nh1, ip2, nh2))
        # too quick to add interface bvi0:1, will prompt "% Unknown interface bvi0"
        time.sleep(30)
        self.spsessions[0].execute("interface bvi0:1 ip address %s /24 nexthop %s" % (ip1_sec, nh1))
        self.spsessions[0].execute("interface bvi1:1 ip address %s /24 nexthop %s" % (ip2_sec, nh2))
        self.spsessions[0].execute("write memory")
        
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'bridge')
        response = self.spsessions[0].execute("show interface bvi0")
        assert_true(ip1 in response and ip1_sec in response)
        response = self.spsessions[0].execute("show interface bvi1")
        assert_true(ip2 in response and ip2_sec in response)
        if self.beyond817:
            self.reboot()
            self.spsessions[0] = ApplianceSession(self.sps[0])
        
    def switchMode(self):
        self.step.genStep("Switch appliance from Dual Bridge with secondary interface to Server mode.")
        self.spsessions[0].execute("system mode server", timeout=100)
        self.spsessions[0].execute("write memory", timeout=100)
        # Because of bug 32052, following steps were added.
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.reboot_required = False

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def test_PortFlexibilityDualBridgeWithSecondaryInterfaceToServer(self):
        self.systemVxoaPortFlexibilityTemp()
