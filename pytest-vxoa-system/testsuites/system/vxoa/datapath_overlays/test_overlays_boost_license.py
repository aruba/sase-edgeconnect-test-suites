import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysBoostLicense
]
class TestOverlaysBoostLicense(FlowsHelpers, TestCase):
    """
    vxoa-3186:Verify option Boost License works correctly.
    author: yizhang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.port = self.drive_data['port']
        self.app = self.drive_data['app'][0]
        self.tc = str(random.randint(1, 10))
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def test_OverlaysBoostLicense(self):
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Boost License unselected and apply it to appliances." % ol)
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]},
                'boostTraffic': False,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

        self.step.genStep("Send matched traffic from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port)
        time.sleep(5)
        assert_true(self.verifyFlowsCount(expected=1, ports=self.port))

        self.step.genStep("Get flow details - Optimization section.")
        details = self.getFlowDetailRest(val=self.port[0])
        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0369') + '_84107')):
            details = details['Optimization']['Optimization']
        else:
            details = details['General']['Optimization']
        self.step.genStep("Verify option values are correct.")
        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0431'))):
            # as per VXOA-73770, made the changes in verification
            assert_true(details['Map Name'] == 'map1')
            # comment because info changed since 8.0.7
            # assert_true(details['TCP Acceleration Info'] == 'Boost optimization Disabled')
            assert_true(details['Priority in Map'] == 'default')
            assert_true(details['Network Memory'] == 'Disabled')
            assert_true(details['TCP Acceleration Status'] == 'No')
            assert_true(details['Payload Compression'] == 'No')
        else:
            assert_true(details['Map Name'] == '')
            # comment because info changed since 8.0.7
            # assert_true(details['TCP Acceleration Info'] == 'Boost optimization Disabled')
            assert_true(details['Priority in Map'] == '0')
            assert_true(details['Network Memory'] == 'Disabled')
            assert_true(details['TCP Acceleration Status'] == 'No')
            assert_true(details['Payload Compression'] == 'No')

        self.step.genStep("Abort traffic.")
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.spsessions[0].execute("active-flows reset-all")
        time.sleep(20)
        assert_true(self.verifyFlowsCount(expected=0, ports=self.port))

        self.step.genStep("Enable Boost License in overlay and wait for 1 min to ensure the change takes effect.")
        self.gmsrest.updateOverlay(self.ol_id, {'boostTraffic': True})
        time.sleep(60)

        self.step.genStep("Send matched traffic from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port)
        time.sleep(5)
        assert_true(self.verifyFlowsCount(expected=1, ports=self.port))

        self.step.genStep("Get flow details - Optimization section.")
        details = self.getFlowDetailRest(val=self.port[0])
        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0369') + '_84107')):
            details = details['Optimization']['Optimization']
        else:
            details = details['General']['Optimization']
        self.step.genStep("Verify option values are correct.")
        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0431'))):
            # as per VXOA-73770, made the changes in verification
            assert_true(details['Map Name'] == 'map1')
            assert_true(details['TCP Acceleration Status'] == 'Yes')
            assert_false(details['TCP Acceleration Info'] == 'Boost optimization Disabled')
            assert_true(details['Priority in Map'] == 'default')
        else:
            assert_false(details['Map Name'] == '')
            assert_false(details['TCP Acceleration Info'] == 'Boost optimization Disabled')
            assert_false(details['Priority in Map'] == '0')

    def tearDown(self):
        try:
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
