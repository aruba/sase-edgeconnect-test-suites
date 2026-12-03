import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_internet_traffic_default_view
]
class TestBusinessIntentOverlaysInternetTrafficDefaultview(unittest.TestCase):
    """
    GMS-10538 [GMS-Business Intent Overlays]The default view of Internet traffic dialog
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.sel = Sel()
        self.report = BusinessIntentOverlaysTab()
          
    def test_businessIntentOverlaysInternetTrafficDefaultview(self):
        self.step.genStep('Delete the all exist overlays.')
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(30)

        self.step.genStep('Click the internet traffic')
        self.report.be.icon(attr=self.report.el['icon internet_traffic'], section=self.report.el['text def_internet_traffic']).click()

        self.step.genStep("Verify all elements are displayed.")
        assert_true(self.report.be.text(ui_name=self.report.el['text def_internet_traffic'], ignore_hidden=True, section=self.report.el['text def_internet_traffic']).is_displayed())
        #assert_true(self.report.be.text(ui_name=self.report.el['text internet_traffic_does_not_match']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text internal_subnets'], ignore_hidden=True, section=self.report.el['text internal_subnets']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button add'], ignore_hidden=True, section=self.report.el['text internal_subnets']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button bulk_add_replace'], ignore_hidden=True, section=self.report.el['text internal_subnets']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button save'], ignore_hidden=True, section=self.report.el['text internal_subnets']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button close'], ignore_hidden=True, section=self.report.el['text internal_subnets']).is_displayed())

        self.step.genStep("Verify table header is correct.")
        exp_hdr = list(self.report.be.dict_filter(self.report.el, ['table subnet_mask']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))

    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text def_internet_traffic']).click(5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
