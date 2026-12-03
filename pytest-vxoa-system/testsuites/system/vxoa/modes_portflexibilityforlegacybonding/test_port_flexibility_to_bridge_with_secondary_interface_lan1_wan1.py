import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase6,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityBridgeWithSecondaryInterfaceLan1Wan1,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityBridgeWithSecondaryInterfaceLan1Wan1(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3700:Change to Bridge with Secondary Interface - LAN1-LAN-if, WAN1-WAN-if
    author: xtu
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'bridge'
        self.ip = self.tb_para['SP5_APPIP']
        self.nh = re.findall(r'.*\.', self.ip)[0] + '1'
        self.sec_ip = "%s%s" % (re.findall(r'.*\.', self.ip)[0], int(re.findall(r'.*\.(.*)', self.ip)[0]) + 1)
        self.wanIPs = [[self.ip, self.tgs[1]['app_ip']], [self.sec_ip, self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return ['no interface bvi0:1', 'no interface bvi0', 'no interface bvi1', 'no interface bvi2'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        self.step.genStep("Switch appliance to Bridge with Secondary Interface - LAN1-LAN-if, WAN1-WAN-if mode.")
        self.spsessions[0].execute("no interface bvi0")
        self.spsessions[0].execute("no interface bvi1")
        self.spsessions[0].execute("no interface bvi2")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.step.genStep("Verify Port list CLI command")
        self.spsessions[0].execute("interface bvi0 ip address %s /24 nexthop %s portlist lan1,wan1" % (self.ip, self.nh))
        time.sleep(10)
        self.spsessions[0].execute("system mode bridge bvi0 inbound-max-bw 0")
        self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 2000")
        self.spsessions[0].execute("interface bvi0:1 ip address %s /24 nexthop %s" % (self.sec_ip, self.nh))
        self.spsessions[0].execute("interface bvi0:1 inbound-max-bw 0")
        self.spsessions[0].execute("interface bvi0:1 outbound-max-bw 2000")
        self.spsessions[0].execute("write memory")

    def after(self):
        self.step.genStep("Verify the interfaces are displayed via the CLI")
        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(self.ip in sys_info['IP Address (bvi0)'])
        self.step.genStep("Verify the routing table is not corrupted after a mode or interface is added")
        response = self.spsessions[0].execute("show ip route")
        assert_true("bvi0" in response)
        response = response.split('\n')
        for item in response:
            if("bvi0" in item):
                assert_true(self.nh in item)
                break
            else:
                continue

    def test_PortFlexibilityBridgeWithSecondaryInterfaceLan1Wan1(self):
        self.systemVxoaPortFlexibilityTemp()
