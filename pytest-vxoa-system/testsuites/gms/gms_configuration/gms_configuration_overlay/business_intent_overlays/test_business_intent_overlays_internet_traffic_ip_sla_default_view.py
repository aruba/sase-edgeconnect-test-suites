import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_internet_traffic_ip_sla_default_view
]
class TestBusinessIntentOverlaysInternetTrafficIpSLADefaultview(unittest.TestCase):
    """
    GMS-10616 [GMS-configuration-Business Intent Overlays]The default view of 'IP SLA Rule Destination' in Business Intent Overlays
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.sel = Sel()
        self.report = BusinessIntentOverlaysTab()
          
    def test_businessIntentOverlaysInternetTrafficIpSLADefaultview(self):
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(30)

        self.step.genStep('Click the "Break Out Locally Using These Interfaces"')
        self.report.be.icon(attr=self.report.el['icon ip_sla_icon'], section=self.report.el['text break_out_primary_backup']).click()

        self.step.genStep("Verify all elements are displayed.")
        assert_true(self.report.be.text(ui_name=self.report.el['text ip_sla_rule'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text select_ping'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text suitable_for'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())

        assert_true(self.report.be.textarea(ui_name=self.report.el['textarea ip_sla_rule_desti'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox ip_sla_keep_alive_interval'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox ip_sla_up_threshold'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox ip_sla_down_threshold'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox ip_sla_interval'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())

        assert_true(self.report.be.button(ui_name=self.report.el['button save'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button close'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).is_displayed())

    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text ip_sla_rule']).click(5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
