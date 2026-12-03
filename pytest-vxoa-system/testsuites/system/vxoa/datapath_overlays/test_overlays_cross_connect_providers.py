import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.test_overlays_cross_connect_providers
]
class TestBussinessIntentOverlaysCrossConnectProviders(FlowsHelpers, TestCase):
    """
    vxoa-3179:Verify option Cross Connect Providers works correctly.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()
        
    def test_bussinessIntentOverlaysCrossConnectProviders(self):
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with traffic access policy(lan port) set as '%s' and apply it to appliances." % (ol, self.drive_data['lan_labels'][0]))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]}, 
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]],wan_labels[self.drive_data['wan_labels'][1]]],"backup": []},"crossConnect": False}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        
        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)
        
        self.step.genStep("Verify 2 underlay tunnels are created under the overlay tunnel automatically.")
        this_app = self.sps[0]
        other_app =  self.sps[1]
        other_app_name = other_app['name'].upper()
        sp_1 = self.spsessions[0]
        show_tunnel_result = sp_1.execute('show tunnel')
        
        underlay_1 = "to_"+other_app_name+"_" + self.drive_data['wan_labels'][0]+"-"+self.drive_data['wan_labels'][0]
        underlay_2 = "to_"+other_app_name+"_" + self.drive_data['wan_labels'][1]+"-"+self.drive_data['wan_labels'][1]
        self.step.genInfo("======%s." % underlay_1)
        self.step.genInfo("======%s." % underlay_2)
        assert_true(underlay_1 in show_tunnel_result)
        assert_true(underlay_2 in show_tunnel_result)
        overlay = "to_"+other_app_name+"_"+ol
        self.step.genInfo("======%s." % overlay)
        assert_true(overlay in show_tunnel_result)
        
        self.step.genStep("Modify the overlay, check option 'Cross Connect Providers' and save.")
        data = {"crossConnect": True}
        self.gmsrest.updateOverlay(self.ol_id,data)

        wan_num = len(unittest_globals.UnitTestGlobals.getTestbed().WEs())
        if wan_num == 1:
            self.step.genStep("Verify 4 underlay tunnels are created automatically..")
            self.verifyTunnelsUpCount(self.spsessions, max_tun=5)
        else:
            self.step.genStep("Verify 2 underlay tunnels are created automatically..")
            self.verifyTunnelsUpCount(self.spsessions, max_tun=3)

        self.step.genStep("Verify 4 underlay tunnels are created under the overlay tunnel automatically.")
        show_tunnel_result_2 = sp_1.execute('show tunnel')

        underlay_1 = "to_"+other_app_name+"_" + self.drive_data['wan_labels'][0]+"-"+self.drive_data['wan_labels'][0]
        underlay_2 = "to_"+other_app_name+"_" + self.drive_data['wan_labels'][1]+"-"+self.drive_data['wan_labels'][1]
        underlay_3 = "to_"+other_app_name+"_" + self.drive_data['wan_labels'][0]+"-"+self.drive_data['wan_labels'][1]
        underlay_4 = "to_"+other_app_name+"_" + self.drive_data['wan_labels'][1]+"-"+self.drive_data['wan_labels'][0]
        assert_true(underlay_1 in show_tunnel_result_2)
        assert_true(underlay_2 in show_tunnel_result_2)
        if wan_num == 1:
            assert_true(underlay_3 in show_tunnel_result_2)
            assert_true(underlay_4 in show_tunnel_result_2)
        overlay = "to_"+other_app_name+"_"+ol
        assert_true(overlay in show_tunnel_result_2)

    def tearDown(self):
        try:
            list(map(lambda x: x.close(), self.spsessions))
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
