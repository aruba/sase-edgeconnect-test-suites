import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityTriInlineRouterToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityTriInlineRouterToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3438:Change from Tri Inline Router to Server
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'server'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = False
        self.flow_test_required = True

    def getOrigModeConfig(self):
        return ['no system routing inline'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - tri inline router.")
        newLan0IP = self.drive_data['server_to_inlinerouter_lan0_ip'][0]
        newLan1IP = self.drive_data['server_to_inlinerouter_lan1_ip'][0]
        newLan2IP = self.drive_data['server_to_inlinerouter_lan2_ip'][0]
        ip1 = self.tgs[0]['app_ip']
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para['SP11_APPIP']
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        ip3 = self.tb_para['SP13_APPIP']
        nh3 = re.findall(r'.*\.', ip3)[0] + '1'

        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        
        self.spsessions[0].execute("system mode router")
        list(map(lambda x: self.spsessions[0].execute("no system router rtr%s" % x), list(range(1, 7))))
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % newLan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (ip1, nh1))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % ip1)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % ip1)
        
        self.spsessions[0].execute("system router rtr3 create interface lan1 lan")
        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 0" % newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 0" % newLan1IP)
        self.spsessions[0].execute("system router rtr4 create interface wan1 wan")
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (ip2, nh2))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % ip2)
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000" % ip2)
        
        self.spsessions[0].execute("system router rtr5 create interface lan2 lan")
        self.spsessions[0].execute("system router rtr5 ip %s /24 nexthop 0.0.0.0 vlan 0" % newLan2IP)
        self.spsessions[0].execute("system router rtr5 ip %s inbound-max-bw 0" % newLan2IP)
        self.spsessions[0].execute("system router rtr5 ip %s outbound-max-bw 0" % newLan2IP)
        self.spsessions[0].execute("system router rtr6 create interface wan2 wan")
        self.spsessions[0].execute("system router rtr6 ip %s /24 nexthop %s vlan 0" % (ip3, nh3))
        self.spsessions[0].execute("system router rtr6 ip %s inbound-max-bw 0" % ip3)
        self.spsessions[0].execute("system router rtr6 ip %s outbound-max-bw 4000" % ip3)
        
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")
        
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router-inline')
        assert_true(newLan0IP in sys_info['IP Address (lan0)'])
        assert_true(ip1 in sys_info['IP Address (wan0)'])
        assert_true(newLan1IP in sys_info['IP Address (lan1)'])
        assert_true(ip2 in sys_info['IP Address (wan1)'])
        assert_true(newLan2IP in sys_info['IP Address (lan2)'])
        assert_true(ip3 in sys_info['IP Address (wan2)'])
        
    def switchMode(self):
        self.step.genStep("Switch appliance from Tri Inline Router to Server mode.")
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.restoreVmNetwork()
        self.sps[0]['mgmt_addr'] = str(dict(ApMgmGlobals.getApplianceByIndex(self.spa))['mgmt_addr'])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        
    def test_PortFlexibilityTriInlineRouterToServer(self):
        self.systemVxoaPortFlexibilityTemp()

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs_info)
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            time.sleep(15)
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            # Restore vm configuration
            self.restoreVmNetwork()
            time.sleep(100)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)