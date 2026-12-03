import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityServerToDualRouterWithVLANBonding,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToDualRouterWithVLANBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3659:Change from Server to Dual Router, 1 VLAN wan0, 1 VLAN wan1 with Bonding
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'router'
        self.reboot_required = True
        self.vm_config_required = True
        self.flow_test_required = False
        self.bonding_enabled = True
        self.ips = []

    def getOrigModeConfig(self):
        return ["system bonding disable"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Dual Router mode.")
        ip1 = self.tgs[0]['app_ip']
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para["SP11_APPIP"]
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip1,nh1,ip2,nh2))
        self.ips = [ip1, ip2]

        sp_version = getApplianceVersion(self.spsessions[0])
        if sp_version.startswith('8.0'):
            nexthop = re.findall(r'.*\.', self.tb_para['SP10_VLANIP'])[0] + '1'
            self.spsessions[0].execute("interface wan0.%s ip address %s /24 nexthop %s" % (self.tb_para['SP10_VLANID'], self.tb_para['SP10_VLANIP'], nexthop))

            nexthop = re.findall(r'.*\.', self.tb_para['SP11_VLANIP'])[0] + '1'
            self.spsessions[0].execute("interface wan1.%s ip address %s /24 nexthop %s" % (self.tb_para['SP11_VLANID'], self.tb_para['SP11_VLANIP'], nexthop))
        else:
            nexthop = re.findall(r'.*\.', self.tb_para['SP10_VLANIP'])[0] + '1'
            self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (self.tb_para['SP10_VLANIP'], nexthop, self.tb_para['SP10_VLANID']))

            nexthop = re.findall(r'.*\.', self.tb_para['SP11_VLANIP'])[0] + '1'
            self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan %s" % (self.tb_para['SP11_VLANIP'], nexthop, self.tb_para['SP11_VLANID']))

        self.spsessions[0].execute("write memory")
        self.reboot()

        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"

        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])

        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.spsessions[0].execute("system bonding enable")

    def after(self):
        response = self.spsessions[0].execute("show system")
        for i in range(len(self.ips)):
            assert_true(self.ips[i] in response)

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityServerToDualRouterWithVLANBonding(self):
        self.systemVxoaPortFlexibilityTemp()
