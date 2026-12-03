import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityQuadRouterVLANToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityQuadRouterVLANToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3681:Change from Quad Router, 1 VLAN wan0, 1 VLAN wan1, 1 VLAN wan2, 1 VLAN wan3 to Server
    author: ytan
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
        self.sp_version = getApplianceVersion(self.spsessions[0])

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - Quad router 1 VLAN per interface mode.")
        ip = self.tgs[0]['app_ip']
        nh = re.findall(r'.*\.', ip)[0] + '1'
        vid = self.tb_para['SP10_VLANID']
        vip = self.tb_para['SP10_VLANIP']
        vnh = re.findall(r'.*\.', vip)[0] + '1'

        ip2 = self.tb_para["SP11_APPIP"]
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        vid2 = self.tb_para['SP11_VLANID']
        vip2 = self.tb_para['SP11_VLANIP']
        vnh2 = re.findall(r'.*\.', vip2)[0] + '1'

        ip3 = self.tb_para["SP15_APPIP"]
        nh3 = re.findall(r'.*\.', ip3)[0] + '1'
        vid3 = self.tb_para['SP12_VLANID']
        vip3 = self.tb_para['SP12_VLANIP']
        vnh3 = re.findall(r'.*\.', vip3)[0] + '1'

        ip4 = self.tb_para["SP16_APPIP"]
        nh4 = re.findall(r'.*\.', ip4)[0] + '1'
        vid4 = self.tb_para['SP13_VLANID']
        vip4 = self.tb_para['SP13_VLANIP']
        vnh4 = re.findall(r'.*\.', vip4)[0] + '1'

        # self.reboot()
        # self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        # self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        # self.spsessions[0].close()
        # self.spsessions[0] = ApplianceSession(self.sps[0])

        #not supported on 8.0 yet
        if self.sp_version.startswith('8.0'):
            self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s wan2 %s /24 nh %s wan3 %s /24 nh %s" % (ip, nh, ip2, nh2, ip3, nh3, ip4, nh4))
            self.spsessions[0].execute("interface wan0.%s ip address %s /24 nexthop %s" % (vid, vip, vnh))
            self.spsessions[0].execute("interface wan1.%s ip address %s /24 nexthop %s" % (vid2, vip2, vnh2))
            self.spsessions[0].execute("interface wan2.%s ip address %s /24 nexthop %s" % (vid3, vip3, vnh3))
            self.spsessions[0].execute("interface wan3.%s ip address %s /24 nexthop %s" % (vid4, vip4, vnh4))
            self.spsessions[0].execute("write memory")

            time.sleep(10)
            self.reboot()
            session.waitForAppliancesToReboot([self.spsessions[0]])
            time.sleep(10)
            self.spsessions[0].close()
            self.spsessions[0] = ApplianceSession(self.sps[0])

        else:
            self.configureRouteMode(self.spsessions[0], [ip, ip2, ip3, ip4], [nh, nh2, nh3, nh4], ['wan0', 'wan1', "wan2", "lan0"])
            self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (vip, vnh, vid))
            self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan %s" % (vip2, vnh2, vid2))
            self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop %s vlan %s" % (vip3, vnh3, vid3))
            self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan %s" % (vip4, vnh4, vid4))
            self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')
        assert_true(ip in sys_info['IP Address (wan0)'])
        assert_true(ip2 in sys_info['IP Address (wan1)'])
        assert_true(ip3 in sys_info['IP Address (wan2)'])
        assert_true(ip4 in sys_info['IP Address (lan0)'])

    def switchMode(self):
        self.step.genStep("Switch appliance from Quad Router 1 VLAN mode to Server mode.")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("show system")
        #Because of bug 32052, following steps were added.
        self.reboot()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        time.sleep(10)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot noconfirm")
        self.spsessions[0].close()

    def test_PortFlexibilityQuadRouterVLANToServer(self):
        self.systemVxoaPortFlexibilityTemp()

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs_info)

            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            # Restore vm configuration
            # self.restoreVmNetwork()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)