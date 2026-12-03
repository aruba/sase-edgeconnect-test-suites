import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dual_bridge,
    pytest.mark.dynamicpathcontrol,
    pytest.mark.TestDPCLowLatency,
    pytest.mark.skip()
]
class TestDPCLowLatency(FlowsHelpers, TestCase):
    """
    vxoa-3072:DCP using low latency
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.wanem = createWanemCliSession()
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.tnames = [['auto_tun_%s_to_%s' % (self.tgs[0]['app_ip'], self.tgs[2]['app_ip']), 
                        'auto_tun_%s_to_%s' % (self.tgs[1]['app_ip'], self.tgs[3]['app_ip'])],
                       ['auto_tun_%s_to_%s' % (self.tgs[2]['app_ip'], self.tgs[0]['app_ip']), 
                        'auto_tun_%s_to_%s' % (self.tgs[3]['app_ip'], self.tgs[1]['app_ip'])]]
    
    def sendFlows(self, interval=5):
        sendTrafficsOnPortsByTcpPerf(self.test_tgs[0], self.test_tgs[1], self.port, optimized=0, number=4, duration=1200)
        self.step.genInfo("Wait for %s seconds." % interval)
        time.sleep(interval)

    def addSubnet(self, spsession):
        spsession.execute(("subnet " + lab_credentials.get('ip_0667') + "/24 nexthop " + lab_credentials.get('ip_0666') + " interface wan0"))
        spsession.execute(("subnet " + lab_credentials.get('ip_0667') + "/24 nexthop " + lab_credentials.get('ip_0666') + " interface wan0 advertize enable"))
        spsession.execute(("subnet " + lab_credentials.get('ip_0670') + "/24 nexthop " + lab_credentials.get('ip_0669') + " interface lan0"))
        spsession.execute(("subnet " + lab_credentials.get('ip_0670') + "/24 nexthop " + lab_credentials.get('ip_0669') + " interface lan0 advertize enable"))

    def abortFlows(self):
        abortSendTrafficsByTcpPerf(self.test_tgs[0], self.test_tgs[1])
    
    def test_DPCLowLatency(self):
        self.step.genStep("Configure on wanem: Configure eth1 with higher bandwidth with minimum latency & loss; \n\
                           Configure eth2 with same bandwidth with highter latency & same loss.")
        cfgWanDelayLoss(self.wanem, "2000 2000 0 0", "2000 2000 300 0")
        self.addSubnet(self.spsessions[0])
        
        self.step.genStep("Set Route Policy, ensure only one user defined route policy exists with following Set Actions.\n\
                           Destination: Auto Optimized\n\
                           Path: Low-latency\n\
                           Fallback: pass-thru\n")
        for spsession in self.spsessions:
            deleteRoutePolicies(spsession)
            printCliError(spsession.execute("route-map map1 1 match protocol ip any any"))
            printCliError(spsession.execute("route-map map1 1 set auto-opt-low-latency if-down pass-through"))
        
        self.step.genStep('Ensure "automatically establish tunnels" and "use shared subnet information" are enabled.')
        for spsession in self.spsessions:
            printCliError(spsession.execute("system auto-tunnel enable"))
            printCliError(spsession.execute("system auto-subnet enable"))
        
        self.step.genStep("Send flows from TG1 to TG3, then verify.")
        self.expFlows = [[[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[0][0]]], 
                    [[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[1][0]]]]
        self.test_tgs = [self.tgs[2], self.tgs[0]]
        assert_true(self.verifyFlows(0,4,60,ports=self.port))


        self.verify_AutoTunnel()
        
        self.step.genStep("Send flows from TG2 to TG4, then verify.")
        self.expFlows = [[[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[0][0]], [self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[0][0]]], 
                    [[self.app, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], self.tnames[1][0]], [self.app, self.tgs[1]['datapath_ip'], self.tgs[3]['datapath_ip'], self.tnames[1][0]]]]
        self.test_tgs = [self.tgs[3], self.tgs[1]]
        assert_true(self.verifyFlows(4,8,60,ports=self.port))

    def verify_AutoTunnel(self):
        self.tgs[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_0672') + " &"))
        self.tgs[1]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_0674') + " &"))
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
        self.tgs[0]["tgsess"].execute("killall ping")
        self.tgs[1]["tgsess"].execute("killall ping")
        
    def tearDown(self):
        try:
            self.test_tgs = [self.tgs[2], self.tgs[0]]
            self.abortFlows()
            self.test_tgs = [self.tgs[3], self.tgs[1]]
            self.abortFlows()
            clearAllTgInfos(self.tgs)
            cfgWanDelayLoss(self.wanem, "20000 20000 0 0", "20000 20000 0 0")
            rmWanemDelay(self.wanem)
            closeWanemCliSession(self.wanem)
            deleteTunnel(self.spsessions)
            for spsession in self.spsessions:
                spsession.execute("system auto-tunnel disable")
                deleteRoutePolicies(spsession)
                spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
