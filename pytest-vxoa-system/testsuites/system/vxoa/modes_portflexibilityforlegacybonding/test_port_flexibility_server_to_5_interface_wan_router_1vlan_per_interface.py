import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_2,
    pytest.mark.TestPortFlexibilityServerTo5InterfaceWanRouter1VLANPerInterface,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerTo5InterfaceWanRouter1VLANPerInterface(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3660:Change from server to 5 WAN-If Interface Router, 1 VLAN per interface
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'router'
        self.vm_config_required = False
        self.flow_test_required = True
        self.reboot_required = False
        # self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP10_VLANIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP11_APPIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP11_VLANIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP15_APPIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP12_VLANIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP16_APPIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP13_VLANIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP17_APPIP"], self.tgs[1]['app_ip']],
        #                [self.tb_para["SP14_VLANIP"], self.tgs[1]['app_ip']]]
        # self.tgdpIPs = [[self.tb_para["TG1_DPIP"], self.tb_para["TG2_DPIP"]],
        #                 [self.tb_para["TG12_DPIP"], self.tb_para["TG2_DPIP"]],
        #                 [self.tb_para["TG15_DPIP"], self.tb_para["TG2_DPIP"]],
        #                 [self.tb_para["TG20_DPIP"], self.tb_para["TG2_DPIP"]],
        #                 [self.tb_para["TG21_DPIP"], self.tb_para["TG2_DPIP"]]]
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],
                      [self.tb_para["SP10_VLANIP"], self.tgs[1]['app_ip']],
                      [self.tb_para["SP17_APPIP"], self.tgs[1]['app_ip']],
                      [self.tb_para["SP14_VLANIP"], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIP"], self.tb_para["TG2_DPIP"]],
                       [self.tb_para["TG21_DPIP"], self.tb_para["TG2_DPIP"]]]

        self.tgs_info[9]['datapath_ip'] = self.tb_para['TG20_DPIP']
        self.tgs_info[10]['datapath_ip'] = self.tb_para['TG21_DPIP']
        self.ips = []

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Switch appliance from server mode to 5 interface wan router 1 vlan per interface mode.")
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
        self.ips = [ip1, ip2, ip3, ip4, ip5]

    def after(self):
        response = self.spsessions[0].execute("show system")
        for i in range(len(self.ips)):
            assert_true(self.ips[i] in response)

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")
        self.step.genStep("Change tga network configuration:")
        ips = [self.tb_para["TG20_DPIP"], self.tb_para["TG21_DPIP"]]
        gateways = [self.tb_para["SP16_APPIP"], self.tb_para["SP17_APPIP"]]
        tgsessions = [[x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG20_MGMTIP"]][0]["tgsess"], [x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG21_MGMTIP"]][0]["tgsess"]]
        for i in range(len(ips)):
            self.configEth1Interface(tgsessions[i], ips[i], gateways[i])

    def restoreTgNetwork(self):
        ips = [self.tb_para["TG10_DPIP"], self.tb_para["TG11_DPIP"]]
        gateways = [self.tb_para["SP1_APPIP"], self.tb_para["SP11_APPIP"]]
        tgsessions = [[x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG20_MGMTIP"]][0]["tgsess"],
                      [x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG21_MGMTIP"]][0]["tgsess"]]

        for i in range(len(tgsessions)):
            self.configEth1Interface(tgsessions[i], ips[i], gateways[i])

    def test_PortFlexibilityServerTo5InterfaceWanRouter1VLANPerInterface(self):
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
            # Restore vm configuration
            #self.restoreVmNetwork()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)