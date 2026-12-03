import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase4,
    pytest.mark.port_flexibility1_3,
    pytest.mark.TestPortFlexibility6InterfaceWanRouterToDualInlineRouterWithBonding,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibility6InterfaceWanRouterToDualInlineRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3616:Change from 6 interface WAN Router to Dual Inline Router with Bonding
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'router-inline'
        self.reboot_required = True
        self.flow_test_required = False
        self.bonding_enabled = True
        self.ips = []
        self.verify_ip_table = True

    def getOrigModeConfig(self):
        return ["no system routing inline", "system bonding disable"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - 6 Interface Wan router.")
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
        ip6 = self.tb_para["SP18_APPIP"]
        nexthop6 = re.findall(r'.*\.', ip6)[0] + '1'

        # self.reboot()
        # self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        # self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        # self.spsessions[0].close()
        # self.spsessions[0] = ApplianceSession(self.sps[0])

        self.configureRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4, ip5, ip6], [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5, nexthop6], ['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')

    def switchMode(self):
        self.step.genStep("Switch appliance from 6 Interface Wan router to Dual Inline router mode with Bonding.")
        ip3 = self.tb_para["SP1_APPIP"]
        nexthop3 = re.findall(r'.*\.', ip3)[0] + '1'
        ip4 = self.tb_para["SP11_APPIP"]
        nexthop4 = re.findall(r'.*\.', ip4)[0] + '1'

        ipsplitter = re.split(r'\.', ip3)
        ip1 = '{0}.{1}.{2}.{3}'.format(ipsplitter[0], ipsplitter[1], int(ipsplitter[2]) + 10, ipsplitter[3])
        nexthop1 = "0.0.0.0"

        ipsplitter = re.split(r'\.', ip4)
        ip2 = '{0}.{1}.{2}.{3}'.format(ipsplitter[0], ipsplitter[1], int(ipsplitter[2]) + 10, ipsplitter[3])
        nexthop2 = "0.0.0.0"

        self.ips = [ip1, ip2, ip3, ip4]
        self.configureInlineRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4], [nexthop1, nexthop2, nexthop3, nexthop4], ['lan0', 'lan1', 'wan0', 'wan1'])
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")

    def after(self):
        response = self.spsessions[0].execute("show system")
        for i in range(len(self.ips)):
            assert_true(self.ips[i] in response)

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_TestPortFlexibility6InterfaceWanRouterToDualInlineRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs_info)

            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            # Restore vm configuration
            self.restoreVmNetwork()
            time.sleep(100)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
