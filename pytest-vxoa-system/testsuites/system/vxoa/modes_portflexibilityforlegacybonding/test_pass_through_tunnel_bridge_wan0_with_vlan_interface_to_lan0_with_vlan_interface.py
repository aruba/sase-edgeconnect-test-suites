import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.TestPortFlexibilityPassThroughTunnelBridgeWan0WithVlanInterfaceToLan0WithVlanInterface,
    pytest.mark.running_on_vxa_vxb1
]
class TestPortFlexibilityPassThroughTunnelBridgeWan0WithVlanInterfaceToLan0WithVlanInterface(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-4061:Single Bridge Mode - Wan0, LAN-if with VLAN interface to LAN0, WAN-if with VLAN interface
    author: xtu
    configure to not run for VXOA-32564
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'bridge'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"]) # This name is from Components section
        self.tgs_info[0]["datapath_ip"] = self.tb_para['TG1_VLANIP']
        self.wanIPs = [[self.tb_para['SP10_VLANIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_VLANIP'], self.tb_para['TG2_DPIP']]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return ["no interface bvi0.%s" % self.tb_para['SP10_VLANID']] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        interfaceNames = ["bvi0"]
        lanIfs = ["wan0"]
        wanIfs = ["lan0"]
        self.step.genStep("Change to bridge mode")
        self.spsessions[0].execute("no system mode")
        ips = [self.tb_para['SP16_APPIP']]
        nhs = [re.findall(r'.*\.', ips[0])[0] + '1']
        vid = self.tb_para['SP10_VLANID']
        self.vip = self.tb_para['SP10_VLANIP']
        vnh = re.findall(r'.*\.', self.vip)[0] + '1'
        self.sec_ip = "%s%s" % (re.findall(r'.*\.', ips[0])[0], int(re.findall(r'\d+$', ips[0])[0]) + 1)
        for i in range(len(interfaceNames)):
            self.spsessions[0].execute("interface %s ip address %s /24 nexthop %s portlist %s,%s" % (interfaceNames[i], ips[i], nhs[i], lanIfs[i], wanIfs[i]))
            time.sleep(10)
            self.spsessions[0].execute("system mode bridge %s inbound-max-bw 0" % (interfaceNames[i]))
            self.spsessions[0].execute("system mode bridge %s outbound-max-bw 4000" % (interfaceNames[i]))
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s" % (vid, self.vip, vnh))
        time.sleep(10)
        self.spsessions[0].execute("interface bvi0.%s inbound-max-bw 0" % vid)
        self.spsessions[0].execute("interface bvi0.%s outbound-max-bw 4000" % vid)
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        for i in range(len(ips)):
            assert_true(ips[i] in sys_info['IP Address (%s)' % interfaceNames[i]])

        response = self.spsessions[0].execute("show interfaces bvi0.%s" % vid)
        assert_true(self.vip in response)

    def configTgNetwork(self):
        self.step.genStep("On tga4, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.vip)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP1_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def test_PortFlexibilityPassThroughTunnelBridgeWan0WithVlanInterfaceToLan0WithVlanInterface(self):
        self.systemVxoaPassThroughTunnelTemp()
