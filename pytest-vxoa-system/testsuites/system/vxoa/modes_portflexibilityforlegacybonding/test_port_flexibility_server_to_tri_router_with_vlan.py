import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityServerToTriRouterWithVLAN,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToTriRouterWithVLAN(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3665:Change from Server to Tri Router, 1 VLAN wan0, 1 VLAN wan1, 1 VLAN wan2(not support 8.0)
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'router'
        # self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP11_APPIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP15_APPIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para['SP10_VLANIP'], self.tgs[1]['app_ip']],
        #                [self.tb_para['SP11_VLANIP'], self.tgs[1]['app_ip']],
        #                [self.tb_para['SP12_VLANIP'], self.tgs[1]['app_ip']]]
        # self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']],
        #                 [self.tb_para['TG12_DPIP'], self.tgs[1]['datapath_ip']],
        #                 [self.tb_para['TG15_DPIP'], self.tgs[1]['datapath_ip']]]
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],
                       [self.tb_para["SP11_APPIP"], self.tgs[1]['app_ip']],
                       [self.tb_para["SP15_APPIP"], self.tgs[1]['app_ip']],
                       [self.tb_para['SP12_VLANIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']],
                        [self.tb_para['TG15_DPIP'], self.tgs[1]['datapath_ip']]]
        self.sp_version = getApplianceVersion(self.spsessions[0])

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Dual Router mode.")
        ip1 = self.wanIPs[0][0]
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.wanIPs[1][0]
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        ip3 = self.wanIPs[2][0]
        nh3 = re.findall(r'.*\.', ip3)[0] + '1'

        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s wan2 %s /24 nh %s" % (ip1,nh1,ip2,nh2,ip3,nh3))

        nexthop = re.findall(r'.*\.', self.tb_para['SP10_VLANIP'])[0] + '1'
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (self.tb_para['SP10_VLANIP'], nexthop, self.tb_para['SP10_VLANID']))

        nexthop = re.findall(r'.*\.', self.tb_para['SP11_VLANIP'])[0] + '1'
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan %s" % (self.tb_para['SP11_VLANIP'], nexthop, self.tb_para['SP11_VLANID']))

        nexthop = re.findall(r'.*\.', self.tb_para['SP12_VLANIP'])[0] + '1'
        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop %s vlan %s" % (self.tb_para['SP12_VLANIP'], nexthop, self.tb_para['SP12_VLANID']))

        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityServerToTriRouterWithVLAN(self):
        self.systemVxoaPortFlexibilityTemp()

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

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
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            # Restore vm configuration
            self.restoreVmNetwork()
            time.sleep(100)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

