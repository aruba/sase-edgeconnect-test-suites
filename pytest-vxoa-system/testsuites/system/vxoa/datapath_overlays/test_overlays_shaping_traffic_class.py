import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysShapingTrafficClass
]
class TestOverlaysShapingTrafficClass(FlowsHelpers, TestCase):
    """
    vxoa-3177:Verify flow uses the correct shaping traffic class configured.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.tc = str(random.randint(1,10))
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        list(map(lambda x: deleteQoSPolicies(x), self.spsessions))
        self.vxoa_beyond814 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0294')))
    
    def test_OverlaysShapingTrafficClass(self):
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with shaping traffic class set as '%s' and apply it to appliances." % (ol, self.tc))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, 'trafficClass': self.tc,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],"backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

        priority = 0
        if compareApplianceVersion(self.spsessions[0], "8.2.0"):
            priority = 20001
        else:
            priority = 20000
        
        self.step.genStep("Verify qos policies with priority %s are applied by overlay."%(priority))
        for spsession in self.spsessions:
            spsession.execute("system auto-subnet enable")
            spsession.execute("system auto-subnet add-local-lan enable")
            spsession.execute("system auto-subnet add-local-wan enable")
            result = spsession.execute("show qos-map map1 %s"%(priority))
            act_tc = re.findall(r'Traffic Class.*?(\d+)', result)[0]
            assert_equal(act_tc, self.tc)
            assert_true('%s overlay' % ol in result)
        
        self.step.genStep("Send matched traffic from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port, duration=60)
        time.sleep(15)
        assert_true(self.verifyFlowsCount(expected=1, ports=self.port))
        
        self.step.genStep("Verify flow uses the configuration of new overlay - qos map priority is '20000', traffic class is '%s'." % self.tc)
        for flag in ['no', 'yes']:
            details = self.getFlowDetailRest(col=3, val=self.app, other_app=flag)
            priority = details['General']['QoS']['Priority in Map']
            if priority:
                assert_equal('20000', priority, "Current priority: %s." % priority)
            if flag == 'yes':
                sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
                self.step.genInfo('Get SPA version: %s' % sp_version)
            elif flag == 'no':
                sp_version = getApplianceVersion(self.spsessions[1], "first_3d_int")
                self.step.genInfo('Get SPB version: %s' % sp_version)
            if self.vxoa_beyond814:
                act_tc = details['General']['QoS']['Traffic Class Configured']
            else :
                act_tc = details['General']['QoS']['Traffic Class']
            if act_tc:
                assert_equal(self.tc, act_tc, "Current tc: %s." % act_tc)
        
        self.step.genStep("Abort the traffic and ensure the flows are cleared.")
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        time.sleep(15)
        assert_true(self.verifyFlowsCount(expected=0, ports=self.port))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            resetTunnel()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
