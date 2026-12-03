import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot


pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_traffic_tunneldown_fallbackpassthrough_ilrm,
    pytest.mark.skip()
]
class TestTrafficTunnelDownFallbackPassThroughIlrm(ConfigurationCli, TestCase):
    """
    Test functionality using default route policy as auto optimized and admin down tunnel
    vxoa-3798:Test functionality using default route policy as auto optimized and tunnel down on inline-router
    author: skandula
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # SPs
        self.sps = [ApMgmGlobals.getApplianceByIndex('a'), ApMgmGlobals.getApplianceByIndex('b')]
        #self.step.genInfo(self.sps)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Params
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_ip = self.tb_para['SP1_APPIP']
        self.spb_ip = self.tb_para['SP2_APPIP']
        # TGs
        self.tgs_name = ['skl2-tga', 'skl2-tgb']
        self.tgs = createSpecificTgInfos(self.tgs_name)
        # Tunnels
        self.tunnel_names = ['a2b', 'b2a']

    def test_traffic_tunneldown_fallbackpassthrough_ilrm(self):
        self.__disable()
        self.__configuration()
        self.tunnels = self.__createIPSecTunnels()
        time.sleep(30)
        self.__enable()
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][0]))
        self.__tunneldown()
        time.sleep(30)
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][1]))
        self.__verifyL2Return()
        time.sleep(15)
        self.__tunnelup()
        time.sleep(30)
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][0]))

    def __configuration(self):
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("Delete existing Route Policies")
            deleteRoutePolicies(sess)

            self.step.genStep("Configure default route policy with action as auto optimized")
            sess.execute("route-map map1 10 match matchstr any")
            sess.execute("route-map map1 10 set auto-optimize if-down pass-through-unshaped")

            self.step.genStep("Enable subnet sharing and advertise tg subnet")
            tg_subnet = re.findall(r'.*\.', self.tgs[i]['datapath_ip'])[0] + '0/24'
            sess.execute("system auto-subnet enable")
            sess.execute("system auto-subnet add-local-lan enable")
            sess.execute("system auto-subnet add-local-wan enable")
            sess.execute("no subnet %s" % tg_subnet)
            sess.execute("subnet %s advertize enable" % tg_subnet)

    def __disable(self):        
        self.step.genStep('Disable Always send pass through traffic to the sender')
        self.spsessions[0].execute("system passthru-to-sender disable")

    def __enable(self):
        self.step.genStep('Enable Always send pass through traffic to the sender')
        self.spsessions[0].execute("system passthru-to-sender enable")

    def __createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create ipsec tunnel between appliances.')
        for i,sess in enumerate(self.spsessions):
            local_ip = self.spa_ip if i == 0 else self.spb_ip
            remote_ip = self.spb_ip if i == 0 else self.spa_ip
            name = self.tunnel_names[i]
            self.step.genInfo("tunnel: %s, local ip: %s, remote ip: %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s ipsec enable" % (name))
            sess.execute("interface tunnel %s admin up" % name)

    def __verifyTunnelStatus(self, status):
        for i in range(10):
            self.step.genStep('Verify status is changed to "%s".' % status)
            response = getTunnelInfo(self.spsessions[0])
            if response['Oper'] == status:
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False

    def __tunneldown(self):
        self.step.genStep("tunnel : %s admin down"%(self.tunnel_names[0]))
        self.spsessions[0].execute("interface tunnel %s admin down " % (self.tunnel_names[0]))

    def __tunnelup(self):
        self.step.genStep("tunnel : %s admin up"%(self.tunnel_names[0]))
        self.spsessions[0].execute("interface tunnel %s admin up " % (self.tunnel_names[0]))

    def __verifyL2Return(self):
        self.step.genStep('Generate traffic from tga to tgb')
        pingAbort(self.tgs[0])

        applianceCliToShell(self.spsessions[0])
        cmd = "nohup tcpdump -e -i lan0 host %s -B 4096 > /tmp/vxoa-3798.txt &" % self.tgs[0]['datapath_ip']
        self.spsessions[0].execute("rm -rf /tmp/vxoa-3798.txt")
        self.spsessions[0].execute(cmd)
        applianceShellToCli(self.spsessions[0])

        ret1 = self.tgs[0]["tgsess"].execute("ping %s -c 10" % self.tgs[1]['datapath_ip'])
        time.sleep(10)
        self.spsessions[0].execute("show active-flows")
        self.step.genInfo(ret1)
        self.tgs[0]["tgsess"].execute("killall ping")

        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("killall tcpdump")
        ret2 = self.spsessions[0].execute("cat /tmp/vxoa-3798.txt")
        applianceShellToCli(self.spsessions[0])

        self.step.genStep("Check if 'Always send pass-through traffic to original sender' working as expected")
        self.step.genInfo("ret1.count('icmp_req')=%s" % ret1.count('icmp_req'))
        self.step.genInfo("ret2.count('ICMP echo request')=%s" % ret2.count('ICMP echo request'))
        assert_true(ret1.count("icmp_req") == 0 and ret2.count("ICMP echo request") >= 10)

    def tearDown(self):
        try:
            self.step.genStep("Abort traffic and Close tgs")
            pingAbort(self.tgs[0])
            clearAllTgInfos(self.tgs)

            for i, sess in enumerate(self.spsessions):
                sess.execute("system passthru-to-sender disable")
                deleteRoutePolicies(sess)
                self.step.genStep("Close sp sessions")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
