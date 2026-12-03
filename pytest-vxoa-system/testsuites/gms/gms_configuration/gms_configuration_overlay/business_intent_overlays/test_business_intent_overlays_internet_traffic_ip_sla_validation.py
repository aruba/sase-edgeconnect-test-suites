import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_internet_traffic_ip_sla_validation
]
class TestBusinessIntentOverlaysInternetTrafficIpSLAValidation(unittest.TestCase):
    """
    GMS-10619 [GMS-configuration-Business Intent Overlays]Validations for 'IP SLA rule destination(s)', 'Keep Alive Interval','Up Threshold','Down Threshold'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.sel = Sel()
        self.report = BusinessIntentOverlaysTab()
          
    def test_businessIntentOverlaysInternetTrafficIpSLAValidation(self):
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(30)

        self.step.genStep('Click the "Break Out Locally Using These Interfaces"')
        self.report.be.icon(attr=self.report.el['icon ip_sla_icon'], section=self.report.el['text break_out_primary_backup']).click()

        self.step.genStep("Validations for 'IP SLA rule destination(s)', 'Keep Alive Interval','Up Threshold','Down Threshold'")

        for key,val in list(self.report.be.dict_filter(self.report.el,'textarea ip_sla_','inputbox ip_sla_').items()):
            for f in ['', genRandomChar(str_type = "spec_char",length=10)]:
                self.report.be.auto_detect(element_type=key, ui_name=val, ignore_hidden=True, section=self.report.el['text ip_sla_rule'], axes='following-sibling').set(f)
                self.report.be.button(ui_name=self.report.el['button save'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).click()
                if val in 'IP SLA rule destination(s)':
                    assert_true(self.report.be.text(ui_name=self.report.el['text invalid_ip_sla_rule_desti_message']).is_displayed())
                else:
                    assert_true(self.report.be.text(ui_name=self.report.el['text invalid_sec']).is_displayed())
                self.report.be.button(ui_name=self.report.el['button close'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).click(5)
                self.report.be.icon(attr=self.report.el['icon ip_sla_icon'], section=self.report.el['text break_out_primary_backup']).click(10)

    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text break_out_primary_backup']).click(5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
