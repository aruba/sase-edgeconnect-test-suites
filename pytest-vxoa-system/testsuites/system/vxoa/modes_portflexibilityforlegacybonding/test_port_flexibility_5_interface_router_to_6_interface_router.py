import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase4,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibility5InterfaceRouterTo6InterfaceRouter,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibility5InterfaceRouterTo6InterfaceRouter(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3642:Change from 5 interface WAN Router to 6 interface Router
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.target_mode = 'router'
        self.reboot_required = False
        self.flow_test_required = True
        self.bonding_enabled = False
        # self.wanIPs = [[self.tb_para["SP1_APPIP"], self.tb_para["SP2_APPIP"]]
        #                ,[self.tb_para["SP11_APPIP"], self.tb_para["SP2_APPIP"]]
        #                ,[self.tb_para["SP15_APPIP"], self.tb_para["SP2_APPIP"]]
        #                ,[self.tb_para["SP16_APPIP"], self.tb_para["SP2_APPIP"]]
        #                ,[self.tb_para["SP17_APPIP"], self.tb_para["SP2_APPIP"]]
        #                ,[self.tb_para["SP18_APPIP"], self.tb_para["SP2_APPIP"]]]
        # self.tgdpIPs = [[self.tb_para["TG1_DPIP"], self.tb_para["TG2_DPIP"]]
        #                 ,[self.tb_para["TG12_DPIP"], self.tb_para["TG2_DPIP"]]
        #                 ,[self.tb_para["TG15_DPIP"], self.tb_para["TG2_DPIP"]]
        #                 ,[self.tb_para["TG20_DPIP"], self.tb_para["TG2_DPIP"]]
        #                 ,[self.tb_para["TG21_DPIP"], self.tb_para["TG2_DPIP"]]
        #                 ,[self.tb_para["TG22_DPIP"], self.tb_para["TG2_DPIP"]]]
        self.wanIPs = [[self.tb_para["SP1_APPIP"], self.tb_para["SP2_APPIP"]], [self.tb_para["SP18_APPIP"], self.tb_para["SP2_APPIP"]]]

        self.tgdpIPs = [[self.tb_para["TG1_DPIP"], self.tb_para["TG2_DPIP"]], [self.tb_para["TG22_DPIP"], self.tb_para["TG2_DPIP"]]]
        self.vm_config_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - 5 interface router.")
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

        # self.reboot()
        # self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        # self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        # self.spsessions[0].close()
        # self.spsessions[0] = ApplianceSession(self.sps[0])

        #replace <redacted-ip> with <redacted-ip> for flow testing
        update_tg = [x for x in self.tgs_info if x['datapath_ip'] == self.tb_para["TG10_DPIP"]][0]
        update_tg['datapath_ip'] = self.tb_para["TG20_DPIP"]
        # replace <redacted-ip> with <redacted-ip> for flow testing
        update_tg = [x for x in self.tgs_info if x['datapath_ip'] == self.tb_para["TG11_DPIP"]][0]
        update_tg['datapath_ip'] = self.tb_para["TG21_DPIP"]
        # replace <redacted-ip> with <redacted-ip> for flow testing
        update_tg = [x for x in self.tgs_info if x['datapath_ip'] == self.tb_para["TG16_DPIP"]][0]
        update_tg['datapath_ip'] = self.tb_para["TG22_DPIP"]

        self.configureRouteMode(self.spsessions[0], [ip1,ip2,ip3,ip4,ip5], [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5], ['wan0', 'wan1', 'wan2', 'lan0', 'lan1'])
        self.spsessions[0].execute("write memory")
        self.reboot()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')

    def configTgNetwork(self):
        self.step.genStep("Change tga network configuration:")
        ips = [self.tb_para["TG20_DPIP"], self.tb_para["TG21_DPIP"], self.tb_para["TG22_DPIP"]]
        gateways = [self.tb_para["SP16_APPIP"], self.tb_para["SP17_APPIP"], self.tb_para["SP18_APPIP"]]
        tgsessions = [[x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG20_MGMTIP"]][0]["tgsess"],
                      [x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG21_MGMTIP"]][0]["tgsess"],
                      [x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG22_MGMTIP"]][0]["tgsess"]]
        for i in range(len(ips)):
            self.configEth1Interface(tgsessions[i], ips[i], gateways[i])

    def restoreTgNetwork(self):
        ips = [self.tb_para["TG10_DPIP"], self.tb_para["TG11_DPIP"], self.tb_para["TG16_DPIP"]]
        gateways = [self.tb_para["SP1_APPIP"], self.tb_para["SP11_APPIP"], self.tb_para["SP15_APPIP"]]
        tgsessions = [[x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG20_MGMTIP"]][0]["tgsess"],
                      [x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG21_MGMTIP"]][0]["tgsess"],
                      [x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG22_MGMTIP"]][0]["tgsess"]]

        for i in range(len(tgsessions)):
            self.configEth1Interface(tgsessions[i], ips[i], gateways[i])

    def switchMode(self):
        self.step.genStep("Switch appliance from 5 interface router to 6 interface router mode.")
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

        self.configureRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4, ip5, ip6],
                                [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5, nexthop6],
                                ['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])

        self.spsessions[0].execute("write memory")

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibility5InterfaceRouterTo6InterfaceRouter(self):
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
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            session.waitForAppliancesToReboot([self.spsessions[0]])
            time.sleep(30)
            if self.vm_config_required:
                self.restoreVmNetwork()
            # Restore vm configuration
            #self.restoreVmNetwork()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)