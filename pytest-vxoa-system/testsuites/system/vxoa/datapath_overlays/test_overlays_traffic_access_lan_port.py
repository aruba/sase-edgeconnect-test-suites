import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysTrafficAccessLanPort
]
class TestOverlaysTrafficAccessLanPort(FlowsHelpers, TestCase):
    """
    vxoa-3176:Verify Traffic Access Policy - Traffic on this LAN Port matches correct flow.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
    
    def test_OverlaysTrafficAccessLanPort(self):
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with traffic access policy(lan port) set as '%s' and apply it to appliances." % (ol, self.drive_data['lan_labels'][0]))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, 
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],"backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

        priority_test=0
        if compareApplianceVersion(self.spsessions[0], "8.2.0"):
            priority_test=20001
        else:
            priority_test=20000

        self.step.genStep("Verify route policies with priority %s are applied by overlay."%(priority_test))
        for spsession in self.spsessions:
            result = spsession.execute("show route-map map1 %s"%(priority_test))
            assert_true('%s overlay' % ol in result)
        
        self.step.genStep("Send traffic from tga eth2(Data) to tgb eth2(Data) -- not matched.")
        self.tgs[0]['datapath_ip'] = self.tb_para['TG3_DPIP']
        self.tgs[1]['datapath_ip'] = self.tb_para['TG4_DPIP']
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port)
        time.sleep(5)
        assert_true(self.verifyFlowsCount(expected=1, ports=self.port))
        
        self.step.genStep("Verify flow doesn't use the configuration of new overlay - route map priority is 'default'.")
        for flag in ['no']:
            flowDetailRest = self.getFlowDetailRest(col=3, val=self.drive_data['app'][0], other_app=flag)
            self.step.genInfo("flow detail from rest api: %s" % flowDetailRest)
            priority = flowDetailRest['General']['Route']['Priority in Map']
            if priority:
                assert_equal('default', priority, "Current priority: %s." % priority)
        
        self.step.genStep("Abort the traffic and ensure the flows are cleared.")
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        time.sleep(5)
        assert_true(self.verifyFlowsCount(expected=0, ports=self.port))
        
        self.step.genStep("Resend traffic from tga eth1(Voice) to tgb eth1(Voice) -- matched.")
        self.tgs[0]['datapath_ip'] = self.tb_para['TG1_DPIP']
        self.tgs[1]['datapath_ip'] = self.tb_para['TG2_DPIP']
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port)
        time.sleep(15)
        assert_true(self.verifyFlowsCount(expected=1, ports=self.port))


        if compareApplianceVersion(self.spsessions[0], "8.2.0"):
            self.step.genStep("Verify flow uses the configuration of new overlay - route map priority is '20001'.")
            for flag in ['no']:
                flowDetailRest = self.getFlowDetailRest(col=3, val=self.drive_data['app'][0], other_app=flag)
                self.step.genInfo("flow detail from rest api: %s" % flowDetailRest)
                priority = flowDetailRest['General']['Route']['Priority in Map']
                if priority:
                    assert_equal('20001', priority, "Current priority: %s." % priority)
        else:
            self.step.genStep("Verify flow uses the configuration of new overlay - route map priority is '20000'.")
            for flag in ['no']:
                flowDetailRest = self.getFlowDetailRest(col=3, val=self.drive_data['app'][0], other_app=flag)
                self.step.genInfo("flow detail from rest api: %s" % flowDetailRest)
                priority = flowDetailRest['General']['Route']['Priority in Map']
                if priority:
                    assert_equal('20000', priority, "Current priority: %s." % priority)

        
        self.step.genStep("Abort the traffic and ensure the flows are cleared.")
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        time.sleep(5)
        assert_true(self.verifyFlowsCount(expected=0, ports=self.port))
        
    def tearDown(self):
        try:
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
