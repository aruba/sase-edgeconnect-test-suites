import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityDualHomeRouterWithSecondaryInterfaceToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityDualHomeRouterWithSecondaryInterfaceToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3429:Change from Dual Home Router with Secondary Interface to Server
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
        self.flow_test_required = True
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - dual home router with secondary interface.")
        ip1 = self.tgs[0]['app_ip']
        ip1_sec = "%s%s" % (re.findall(r'.*\.', ip1)[0], int(re.findall(r'\d+$', ip1)[0])+1)
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para['SP11_APPIP']
        ip2_sec = "%s%s" % (re.findall(r'.*\.', ip2)[0], int(re.findall(r'\d+$', ip2)[0])+1)
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip1, nh1, ip2, nh2))
        if self.beyond817:
            self.spsessions[0].execute("wr m", timeout=100)
            self.reboot()
            session.waitForAppliancesToReboot([self.spsessions[0]])
            self.spsessions[0].close()
            time.sleep(50)
            self.spsessions[0] = ApplianceSession(self.sps[0])

            self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan 0" % (ip1_sec, nh1))
            self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 4000" % (ip1_sec))
            self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (ip2_sec, nh2))
            self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % (ip2_sec))

        else:
            self.spsessions[0].execute("interface wan0:1 ip address %s /24 nexthop %s" % (ip1_sec, nh1))
            self.spsessions[0].execute("interface wan1:1 ip address %s /24 nexthop %s" % (ip2_sec, nh2))
        self.spsessions[0].execute("write memory")
        
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')
        response = self.spsessions[0].execute("show interfaces wan0")
        assert_true(ip1 in response and ip1_sec in response)
        response = self.spsessions[0].execute("show interfaces wan1")
        assert_true(ip2 in response and ip2_sec in response)

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot noconfirm")

    def switchMode(self):
        self.step.genStep("Switch appliance from Dual Home Router with Secondary Interface to Server mode.")
        self.spsessions[0].execute("no system router rtr1")
        self.spsessions[0].execute("no system router rtr2")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("system mode server outbound-max-bw 4000")
        self.spsessions[0].execute("wr m", timeout=100)
        # Because of bug 32052, following steps were added.
        self.reboot()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(50)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.reboot_required = False

    def test_PortFlexibilityDualHomeRouterWithSecondaryInterfaceToServer(self):
        self.systemVxoaPortFlexibilityTemp()

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                pingAbort(self.tgs[0])
            self.restoreTgNetwork()
            clearAllTgInfos(self.tgs_info)

            time.sleep(15)
            # Restore route policy, tunnel, system mode
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            #self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            # Restore vm configuration
            #self.restoreVmNetwork()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)