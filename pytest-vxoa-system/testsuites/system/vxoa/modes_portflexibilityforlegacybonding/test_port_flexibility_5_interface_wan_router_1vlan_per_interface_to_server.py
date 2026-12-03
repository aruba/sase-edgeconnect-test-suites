import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibility5InterfaceWanRouter1VLANPerInterfaceToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibility5InterfaceWanRouter1VLANPerInterfaceToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3661:Change from 5 WAN-If Interface Router, 1 VLAN per interface to server
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'server'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']]]
        self.vm_config_required = False
        self.reboot_required = False
        self.flow_test_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - 5 interface wan router 1 vlan per interface mode.")
        ip1 = self.tb_para["SP1_APPIP"]
        nexthop1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para["SP11_APPIP"]
        nexthop2 = re.findall(r'.*\.', ip2)[0] + '1'
        ip3 = self.tb_para["SP15_APPIP"]
        nexthop3 = re.findall(r'.*\.', ip3)[0] + '1'
        ip4 = self.tb_para["SP16_APPIP"]
        nexthop4 = re.findall(r'.*\.', ip4)[0] + '1'
        ip5 = self.tb_para["SP17_APPIP"]
        nexthop5 = re.findall(r'.*\.', ip5)[0] + '1'
        vid1 = self.tb_para['SP10_VLANID']
        vip1 = self.tb_para["SP10_VLANIP"]
        vnh1 = re.findall(r'.*\.', vip1)[0] + '1'
        vid2 = self.tb_para['SP11_VLANID']
        vip2 = self.tb_para["SP11_VLANIP"]
        vnh2 = re.findall(r'.*\.', vip2)[0] + '1'
        vid3 = self.tb_para['SP12_VLANID']
        vip3 = self.tb_para["SP12_VLANIP"]
        vnh3 = re.findall(r'.*\.', vip3)[0] + '1'
        vid4 = self.tb_para['SP13_VLANID']
        vip4 = self.tb_para["SP13_VLANIP"]
        vnh4 = re.findall(r'.*\.', vip4)[0] + '1'
        vid5 = self.tb_para['SP14_VLANID']
        vip5 = self.tb_para["SP14_VLANIP"]
        vnh5 = re.findall(r'.*\.', vip5)[0] + '1'

        # self.reboot()
        # self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        # self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        # self.spsessions[0].close()
        # self.spsessions[0] = ApplianceSession(self.sps[0])

        self.configureRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4, ip5],
                                [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5],
                                ['wan0', 'wan1', 'wan2', 'lan0', 'lan1'])
        self.configureVlan(self.spsessions[0], [vip1, vip2, vip3, vip4, vip5],
                           [vnh1, vnh2, vnh3, vnh4, vnh5],
                           [vid1, vid2, vid3, vid4, vid5])
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')
        assert_true(ip1 in sys_info['IP Address (wan0)'])
        assert_true(ip2 in sys_info['IP Address (wan1)'])
        assert_true(ip3 in sys_info['IP Address (wan2)'])
        assert_true(ip4 in sys_info['IP Address (lan0)'])
        assert_true(ip5 in sys_info['IP Address (lan1)'])

    def switchMode(self):
        self.step.genStep("Switch appliance from 5 interface wan router 1 vlan per interface mode to Server mode.")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        #Because of bug 32052, following steps were added.
        self.reboot()
        self.restoreVmNetwork()
        self.sps[0]['mgmt_addr'] = str(dict(ApMgmGlobals.getApplianceByIndex(self.spa))['mgmt_addr'])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def test_PortFlexibility5InterfaceWanRouter1VLANPerInterfaceToServer(self):
        self.systemVxoaPortFlexibilityTemp()

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot noconfirm")
        self.spsessions[0].close()
