import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
import pdb
pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_routepolicy_autooptimized_bridge,
    pytest.mark.skip()
]
class TestRoutepolicyAsAutooptimizedBridge(ConfigurationCli, TestCase):
    """
    vxoa-3839: Test functionality using default route policy as auto optimized
    Mode:Bridge
    author: skandula
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # SPs
        self.sps = [ApMgmGlobals.getApplianceByIndex('c'), ApMgmGlobals.getApplianceByIndex('b')]
        self.step.genInfo(self.sps)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Params
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spb_ip = self.tb_para['SP2_APPIP']
        self.spc_ip = self.tb_para['SP3_APPIP']
        # TGs
        self.tgs_name = ['skl2-tgc', 'skl2-tgb']
        self.tgs = createSpecificTgInfos(self.tgs_name)
        # Tunnels
        self.tunnel_names = ['c2b', 'b2c']

    def test_routepolicy_autooptimized_bridge(self):
        self.__disable()
        self.__configuration()
        self.__createIPSecTunnels()
        time.sleep(30)
        self.__enable()
        time.sleep(30)
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][0]))
        self.__verifyL2Return()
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
        for i, sess in enumerate(self.spsessions):
            local_ip = self.spc_ip if i == 0 else self.spb_ip
            remote_ip = self.spb_ip if i == 0 else self.spc_ip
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

    def __verifyL2Return(self):
        self.step.genStep('Generate traffic from tgc to tgb')
        pingAbort(self.tgs[0])
        cmd = "nohup tcpdump -e -i eth1 host %s -B 4096 > /tmp/vxoa-3839.txt &" % self.tgs[0]['datapath_ip']
        self.tgs[1]["tgsess"].execute(cmd)

        ret1 = self.tgs[0]["tgsess"].execute("ping %s" % self.tgs[1]['datapath_ip'])
        time.sleep(30)
        self.step.genInfo(ret1)

        self.step.genStep('Verify flow in tunnel')
        self.spsessions[0].execute("sh active-flows")
        self.spsessions[1].execute("sh active-flows")

        self.tgs[1]["tgsess"].execute("killall tcpdump")
        ret2 = self.tgs[1]["tgsess"].execute("cat /tmp/vxoa-3839.txt")

        self.step.genStep("Check if 'Always send pass-through traffic to original sender' working as expected")
        #assert_true('10 packets transmitted, 10 received' in ret)
        #assert_true(ret2.count("ICMP echo request") == 20)
        self.step.genInfo("ret1.count('icmp_req')=%s" % ret1.count('icmp_req'))
        self.step.genInfo("ret2.count('ICMP echo request')=%s" % ret2.count('ICMP echo request'))
        assert_true(ret1.count("icmp_req") >= 1 and ret2.count("ICMP echo request") >= 1)

    def tearDown(self):
        try:
            self.step.genStep("Abort traffic")
            pingAbort(self.tgs[0])

            self.step.genStep("Close TGs")
            clearAllTgInfos(self.tgs)

            self.step.genStep("Remove Route Policies")
            for i, sess in enumerate(self.spsessions):
                deleteRoutePolicies(sess)

            self.step.genStep("Delete Tunnels")
            deleteTunnel(self.spsessions)

            self.__disable()

            self.step.genStep("Close Appliances")
            for i, sess in enumerate(self.spsessions):
                sess.execute('wr m')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
