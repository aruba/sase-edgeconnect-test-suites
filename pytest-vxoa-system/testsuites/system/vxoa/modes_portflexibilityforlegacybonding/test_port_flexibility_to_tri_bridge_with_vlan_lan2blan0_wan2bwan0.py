import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase6,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityTriBridgeWithVlanLan2blan0Wan2bwan0,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityTriBridgeWithVlanLan2blan0Wan2bwan0(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3718:Change to Tri Bridge with VLAN Interface LAN2,Blan0-LAN-if, WAN2,BWan0-WAN-if
    author: xtu
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'bridge'
        self.ip1 = self.tb_para['SP13_APPIP']
        self.nh1 = re.findall(r'.*\.', self.ip1)[0] + '1'
        self.ip2 = self.tb_para['SP3_APPIP']
        self.nh2 = re.findall(r'.*\.', self.ip2)[0] + '1'
        self.vid1 = self.tb_para['SP7_VLANID']
        self.vip1 = self.tb_para['SP7_VLANIP']
        self.vnh1 = re.findall(r'.*\.', self.vip1)[0] + '1'
        self.vid2 = self.tb_para['SP3_VLANID']
        self.vip2 = self.tb_para['SP3_VLANIP']
        self.vnh2 = re.findall(r'.*\.', self.vip2)[0] + '1'
        self.reboot_required = True
        self.bonding_enabled = True
        self.flow_test_required = False

    def getOrigModeConfig(self):
        return ['no interface bvi0.%s' % self.vid1, 'no interface bvi1.%s' % self.vid2, 'no interface bvi0', 'no interface bvi1', 'no interface bvi2', 'system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        self.step.genStep("Switch appliance to Tri Bridge with VLAN Interface LAN2,Blan0-LAN-if, WAN2,BWan0-WAN-if mode.")
        self.spsessions[0].execute("no interface bvi0")
        self.spsessions[0].execute("no interface bvi1")
        self.spsessions[0].execute("no interface bvi2")
        self.spsessions[0].execute("system bonding enable")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.step.genStep("Verify Port list CLI command")
        self.spsessions[0].execute("interface bvi0 ip address %s /24 nexthop %s portlist lan2,wan2" % (self.ip1, self.nh1))
        time.sleep(10)
        self.spsessions[0].execute("system mode bridge bvi0 inbound-max-bw 0")
        self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 1000")
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s" % (self.vid1, self.vip1, self.vnh1))
        self.spsessions[0].execute("interface bvi0.%s inbound-max-bw 0" % self.vid1)
        self.spsessions[0].execute("interface bvi0.%s outbound-max-bw 1000" % self.vid1)
        self.spsessions[0].execute("interface bvi1 ip address %s /24 nexthop %s portlist blan0,bwan0" % (self.ip2, self.nh2))
        time.sleep(10)
        self.spsessions[0].execute("system mode bridge bvi1 inbound-max-bw 0")
        self.spsessions[0].execute("system mode bridge bvi1 outbound-max-bw 1000")
        self.spsessions[0].execute("interface bvi1.%s ip address %s /24 nexthop %s" % (self.vid2, self.vip2, self.vnh2))
        self.spsessions[0].execute("interface bvi1.%s inbound-max-bw 0" % self.vid2)
        self.spsessions[0].execute("interface bvi1.%s outbound-max-bw 1000" % self.vid2)
        self.spsessions[0].execute("write memory")

    def after(self):
        self.step.genStep("Verify the interfaces are displayed via the CLI")
        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(self.ip1 in sys_info['IP Address (bvi0)'])
        assert_true(self.ip2 in sys_info['IP Address (bvi1)'])
        response = self.spsessions[0].execute("show interfaces bvi0")
        assert_true(self.ip1 in response)
        response = self.spsessions[0].execute("show interfaces bvi0.%s" % self.vid1)
        assert_true(self.vip1 in response)
        response = self.spsessions[0].execute("show interfaces bvi1")
        assert_true(self.ip2 in response)
        response = self.spsessions[0].execute("show interfaces bvi1.%s" % self.vid2)
        assert_true(self.vip2 in response)
        response = self.spsessions[0].execute("show bridge bvi0")
        assert_true('lan2' in response)
        assert_true('wan2' in response)
        response = self.spsessions[0].execute("show bridge bvi1")
        assert_true('blan0' in response)
        assert_true('bwan0' in response)
        self.step.genStep("Verify the routing table is not corrupted after a mode or interface is added")
        response = self.spsessions[0].execute("show ip route")
        assert_true("bvi0" in response)
        response = response.split('\n')
        for item in response:
            if("bvi0" in item):
                assert_true(self.nh1 in item)
                break
            else:
                continue

    def test_PortFlexibilityTriBridgeWithVlanLan2blan0Wan2bwan0(self):
        self.systemVxoaPortFlexibilityTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                pingAbort(self.tgs[0])
            self.restoreTgNetwork()
            clearAllTgInfos(self.tgs_info)

            # Restore route policy, tunnel, system mode
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            if self.reboot_required:
                self.reboot()
            # Restore vm configuration
            if self.vm_config_required:
                self.restoreVmNetwork()
                time.sleep(100)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            list(map(lambda x: x.close(), self.spsessions))
            time.sleep(120)
