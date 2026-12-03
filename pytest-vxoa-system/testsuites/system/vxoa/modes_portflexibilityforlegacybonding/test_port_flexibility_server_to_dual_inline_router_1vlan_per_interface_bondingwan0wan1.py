import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityServerToDualInlineRouter1VLANPerInterfaceBondingwan0wan1,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToDualInlineRouter1VLANPerInterfaceBondingwan0wan1(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3682:Change from Server to Dual Inline Router 1 VLAN per interface, bonding wan0wan1
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])

    def init(self):
        self.target_mode = 'router-inline'
        self.vm_config_required = True
        self.ips = []
        self.bonding_enabled = True
        self.flow_test_required = False
        #Because Bonding wan0 and wan1, the interface with the lowest metric is bwan0 not wan0
        #self.verify_ip_table = True
        self.reboot_required = False
        self.skip_errors = False

    def getOrigModeConfig(self):
        return ['no system routing inline', 'system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Dual Inline Router with Bonding for WAN0, WAN1 - 1 VLAN lan0, 1 VLAN lan1, 1 VLAN wan0, 1 VLAN wan1 mode.")
        self.spsessions[0].execute("system bonding enable")
        ip3 = self.tb_para["SP1_APPIP"]
        nexthop3 = re.findall(r'.*\.', ip3)[0] + '1'

        ip1 = self.tb_para["SP16_APPIP"]
        nexthop1 = "0.0.0.0"
        ip2 = self.tb_para["SP17_APPIP"]
        nexthop2 = "0.0.0.0"

        vid1 = self.tb_para['SP13_VLANID']
        vid2 = self.tb_para['SP14_VLANID']
        vid3 = self.tb_para['SP10_VLANID']
        vid4 = self.tb_para['SP11_VLANID']
        vip1 = self.tb_para['SP13_VLANIP']
        vnh1 = "0.0.0.0"
        vip2 = self.tb_para['SP14_VLANIP']
        vnh2 = "0.0.0.0"
        vip3 = self.tb_para['SP10_VLANIP']
        vnh3 = re.findall(r'.*\.', vip3)[0] + '1'
        vip4 = self.tb_para['SP11_VLANIP']
        vnh4 = re.findall(r'.*\.', vip4)[0] + '1'

        self.ips = [ip1, ip2, ip3]
        self.configureInlineRouteMode(self.spsessions[0], [ip1, ip2], [nexthop1, nexthop2], ['lan0', 'lan1'])
        self.spsessions[0].execute("system router rtr3 create interface bwan0 wan")
        self.spsessions[0].execute("system router rtr4 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr5 create interface wan1 wan")

        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0].close()
        time.sleep(90)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop %s vlan 0" % (ip3, nexthop3))
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % (ip3))
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 1000" % (ip3))

        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (vip1, vnh1, vid1))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % (vip1))
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 1000" % (vip1))
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan %s" % (vip2, vnh2, vid2))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % (vip2))
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 1000" % (vip2))

        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan %s" % (vip3, vnh3, vid3))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % (vip3))
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 1000" % (vip3))

        self.spsessions[0].execute("system router rtr5 ip %s /24 nexthop %s vlan %s" % (vip4, vnh4, vid4))
        self.spsessions[0].execute("system router rtr5 ip %s inbound-max-bw 0" % (vip4))
        self.spsessions[0].execute("system router rtr5 ip %s outbound-max-bw 1000" % (vip4))

        self.spsessions[0].execute("write memory")

    def after(self):
        response = self.spsessions[0].execute("show system")
        for i in range(len(self.ips)):
            assert_true(self.ips[i] in response)

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("wr m", timeout=100)
        self.spsessions[0].execute("reboot noconfirm")
        self.spsessions[0].close()

    def test_PortFlexibilityServerToDualInlineRouter1VLANPerInterfaceBondingwan0wan1(self):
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