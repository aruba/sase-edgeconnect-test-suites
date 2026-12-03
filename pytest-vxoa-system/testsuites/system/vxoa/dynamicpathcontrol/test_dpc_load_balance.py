import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dual_bridge,
    pytest.mark.dynamicpathcontrol,
    pytest.mark.TestDPCLoadBalance,
    pytest.mark.skip()
]
class TestDPCLoadBalance(FlowsHelpers, TestCase):
    """
    vxoa-3070:DPC using load balance
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs_info = createAllTgInfos()
        self.wansession = createWanemCliSession()
        self.tnames = [['auto_tun_%s_to_%s' % (self.tgs_info[0]['app_ip'], self.tgs_info[2]['app_ip']), 
                        'auto_tun_%s_to_%s' % (self.tgs_info[1]['app_ip'], self.tgs_info[3]['app_ip'])],
                       ['auto_tun_%s_to_%s' % (self.tgs_info[2]['app_ip'], self.tgs_info[0]['app_ip']), 
                        'auto_tun_%s_to_%s' % (self.tgs_info[3]['app_ip'], self.tgs_info[1]['app_ip'])]]
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]

    def sendFlows(self, interval=30):
        sendTrafficsOnPortsByTcpPerf(self.test_tgs[0], self.test_tgs[1], self.port, optimized=0, number=4, duration=600)
        self.step.genInfo("Wait for %s seconds." % interval)
        time.sleep(interval)

    def abortFlows(self):
        abortSendTrafficsByTcpPerf(self.test_tgs[0], self.test_tgs[1])

    def test_DPCLoadBalance(self):
        for spsession in self.spsessions:
            self.step.genStep('Configure route policies with Destination as "auto optimized", Path as "load balance", Fallback as "pass-through".')
            deleteRoutePolicies(spsession)
            printCliError(spsession.execute("route-map map1 1 match protocol ip any any"))
            printCliError(spsession.execute("route-map map1 1 set auto-opt-balance if-down pass-through"))
            self.step.genStep('Ensure "Automatically establish tunnels" and "Use shared subnet information".')
            printCliError(spsession.execute("system auto-tunnel enable"))
            printCliError(spsession.execute("system auto-subnet enable"))
        
        self.step.genStep('On wanem eth1, configure with higher bandwidth with minimum latency & loss. On wanem eth2, configure with lower bandwidth with highter latenc & 5% loss.')
        cfgWanDelayLoss(self.wansession, "20000 20000 0 0", "20 20 20 5")

        self.step.genStep("Send flows from TG2 to TG4, let the bvi1 tunnel establish automatically.")
        self.expFlows = [[[self.app, self.tgs_info[1]['datapath_ip'], self.tgs_info[3]['datapath_ip'], self.tnames[0][1]]],
                         [[self.app, self.tgs_info[1]['datapath_ip'], self.tgs_info[3]['datapath_ip'], self.tnames[1][1]]]]
        self.test_tgs = [self.tgs_info[3], self.tgs_info[1]]
        self.abortFlows()
        assert_true(self.verifyFlows(0, 4, ports=self.port))
        self.abortFlows()

        self.verify_AutoTunnel()

        self.step.genStep('Send tcp flows from TG1 to TG3. And verify total of four flows are generated between TG1 & TG3 and they should be load balanced between two parallel tunnels.')
        self.expFlows = [[[self.app, self.tgs_info[0]['datapath_ip'], self.tgs_info[2]['datapath_ip'], self.tnames[0][0]],
                          [self.app, self.tgs_info[0]['datapath_ip'], self.tgs_info[2]['datapath_ip'], self.tnames[0][1]]],
                         [[self.app, self.tgs_info[0]['datapath_ip'], self.tgs_info[2]['datapath_ip'], self.tnames[1][0]],
                          [self.app, self.tgs_info[0]['datapath_ip'], self.tgs_info[2]['datapath_ip'], self.tnames[1][1]]]]
        self.abortFlows()
        self.test_tgs = [self.tgs_info[2], self.tgs_info[0]]
        self.abortFlows()
        assert_true(self.verifyFlows(0, 4, ports=self.port))

    def verify_AutoTunnel(self):
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_0672') + " &"))
        self.tgs_info[1]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_0674') + " &"))
        tunnel_names = [("auto_tun_" + lab_credentials.get('ip_0668') + "_to_" + lab_credentials.get('ip_0673')), ("auto_tun_" + lab_credentials.get('ip_0665') + "_to_" + lab_credentials.get('ip_0671'))]
        time.sleep(10)
        for i in range(10):
            output = self.spsessions[0].execute("show tunnel summary")
            lines = output.splitlines()
            for line in lines:
                if line.strip().startswith("auto_tun"):
                    tunnel_name = line.strip().split()[0]
                    if tunnel_name in tunnel_names:
                        continue
                    else:
                        self.step.genInfo("There is tunnel not needed generated, down it!")
                        self.spsessions[0].execute("interface tunnel %s admin down" % tunnel_name)
            time.sleep(2)
        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.tgs_info[1]["tgsess"].execute("killall ping")

    def tearDown(self):
        try:
            self.test_tgs = [self.tgs_info[2], self.tgs_info[0]]
            self.abortFlows()
            self.test_tgs = [self.tgs_info[3], self.tgs_info[1]]
            self.abortFlows()
            time.sleep(60)
            clearAllTgInfos(self.tgs_info)
            cfgWanDelayLoss(self.wansession, "20000 20000 0 0", "20000 20000 0 0")
            rmWanemDelay(self.wansession)
            closeWanemCliSession(self.wansession)
            deleteTunnel(self.spsessions)
            for spsession in self.spsessions:
                spsession.execute("system auto-tunnel disable")
                deleteRoutePolicies(spsession)
                spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
