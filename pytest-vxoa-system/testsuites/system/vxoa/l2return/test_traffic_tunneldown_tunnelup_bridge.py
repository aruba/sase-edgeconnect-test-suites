import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
import pdb

pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_traffic_tunneldown_tunnelup_bridge,
    pytest.mark.skip()
]
class TestTrafficTunnelDownTunnelUpBridge(ConfigurationCli, TestCase):
    """
    Test functionality using default route policy as auto optimized and flap the tunnel
    vxoa-3844:Test functionality using default route policy as auto optimized and flap the tunnel
    Mode:Bridge
    author: skandula
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # SPs
        self.sps = [ApMgmGlobals.getApplianceByIndex('c'), ApMgmGlobals.getApplianceByIndex('a')]
        # self.step.genInfo(self.sps)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Params
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spc_ip = self.tb_para['SP3_APPIP']
        self.spa_ip = self.tb_para['SP1_APPIP']
        # TGs
        self.tgs_name = ['skl2-tgc', 'skl2-tga']
        self.tgs = createSpecificTgInfos(self.tgs_name)
        # Tunnels
        self.tunnel_names = ['c2a', 'a2c']
        # VXOA
        self.beyond_82 = compareApplianceVersion(self.spsessions[0], '8.2')
        # To see any packets you will need to tcpdump the bridge ports, not the BVI device itself on VXOA 8.2+.
        self.bvi_if = 'lan0' if self.beyond_82 else 'bvi0'

    def test_traffic_tunneldown_tunnelup_bridge(self):
        self.__configL2Return(0, 'disable')
        self.__configRoutePolicy()
        self.__createIPSecTunnels()
        self.__configL2Return(0, 'enable')
        time.sleep(60)
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][0]))
        self.__tunnelAdminUpDown(0, 'down')
        time.sleep(15)
        self.__verifyL2Return()
        self.__tunnelAdminUpDown(0, 'up')
        time.sleep(60)
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][0]))

    def __configRoutePolicy(self):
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
            if i==1:
                sess.execute(("ip route " + lab_credentials.get('ip_1109') + " /24 " + lab_credentials.get('ip_1111') + " lan0"))
            else:
                sess.execute(("ip route " + lab_credentials.get('ip_1115') + " /24 " + lab_credentials.get('ip_1116') + " bvi0"))

    def __configL2Return(self, sp, status='enable'):
        self.step.genStep("%s 'Always send pass through traffic to the sender' on %s" % (status, self.sps[sp]["name"]))
        self.spsessions[sp].execute("system passthru-to-sender %s" % status)

    def __createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create ipsec tunnel between appliances.')
        for i, sess in enumerate(self.spsessions):
            local_ip = self.spc_ip if i == 0 else self.spa_ip
            remote_ip = self.spa_ip if i == 0 else self.spc_ip
            name = self.tunnel_names[i]
            self.step.genInfo("tunnel: %s, local ip: %s, remote ip: %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s ipsec enable" % (name))
            sess.execute("interface tunnel %s admin up" % name)

    def __verifyTunnelStatus(self, status):
        for i in range(30):
            self.step.genInfo('The %s time to verify status is changed to "%s".' % (i+1, status))
            response = getTunnelInfo(self.spsessions[0])
            if response['Oper'] == status:
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False

    def __tunnelAdminUpDown(self, sp, status='up'):
        self.step.genStep("Admin %s tunnel: %s" % (self.tunnel_names[sp], status))
        self.spsessions[sp].execute("interface tunnel %s admin %s" % (self.tunnel_names[sp], status))

    def __verifyL2Return(self):
        self.step.genStep('Generate traffic from tgc to tga')
        pingAbort(self.tgs[0])

        applianceCliToShell(self.spsessions[0])
        cmd = "nohup tcpdump -i %s host %s -B 4096 > /tmp/vxoa-3844.txt &" % (self.bvi_if, self.tgs[0]['datapath_ip'])
        self.spsessions[0].execute(cmd)

        ret = self.tgs[0]["tgsess"].execute("ping %s -c 10" % self.tgs[1]['datapath_ip'])
        time.sleep(10)
        self.step.genInfo(ret)

        self.spsessions[0].execute("killall tcpdump")
        ret2 = self.spsessions[0].execute("cat /tmp/vxoa-3844.txt")

        applianceShellToCli(self.spsessions[0])

        self.step.genStep("Check if 'Always send pass-through traffic to original sender' working as expected")
        self.step.genInfo("ret.count('icmp_req')=%s" % ret.count('icmp_req'))
        self.step.genInfo("ret2.count('ICMP echo request')=%s" % ret2.count('ICMP echo request'))
        assert_true(ret.count("icmp_req") == 0 and ret2.count("ICMP echo request") >= 10)

    def tearDown(self):
        try:
            self.step.genStep("Abort traffic and Close tgs")
            pingAbort(self.tgs[0])
            clearAllTgInfos(self.tgs)

            self.__tunnelAdminUpDown(0, 'up')
            self.__configL2Return(0, 'disable')

            for i, sess in enumerate(self.spsessions):
                deleteRoutePolicies(sess)
                self.step.genStep("Close sp sessions")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
