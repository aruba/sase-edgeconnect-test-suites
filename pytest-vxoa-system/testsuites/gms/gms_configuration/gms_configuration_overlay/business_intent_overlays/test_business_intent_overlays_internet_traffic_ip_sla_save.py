import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_internet_traffic_ip_sla_save
]
class TestBusinessIntentOverlaysInternetTrafficIpSLASave(unittest.TestCase):
    """
    GMS-10617 [GMS-configuration-Business Intent Overlays]The save button can work well in 'IP SLA Rule Destination'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.sel = Sel()
        self.report = BusinessIntentOverlaysTab()
          
    def test_businessIntentOverlaysInternetTrafficIpSLASave(self):
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(30)

        self.default_data = getGmsRestSession(GmsRestURL.GMS_IPSLA)
        self.step.genInfo("default_data=====%s."%self.default_data)

        self.step.genStep('Click the "Break Out Locally Using These Interfaces"')
        self.report.be.icon(attr=self.report.el['icon ip_sla_icon'], section=self.report.el['text break_out_primary_backup']).click()

        self.step.genStep("Set the testing data.")
        ip_sla_rule_ui = genRandomChar(str_type = "alphabet",length=10)
        ip_sla_keep_alive_interval_ui = random.randint(1,30)
        ip_sla_up_threshold_ui = random.randint(1,30)
        ip_sla_down_threshold_ui = random.randint(1,30)
        ip_sla_interval_ui = random.randint(1,30)
        self.report.be.textarea(ui_name=self.report.el['textarea ip_sla_rule_desti'], ignore_hidden=True, section=self.report.el['text ip_sla_rule'], axes='following-sibling').set(ip_sla_rule_ui)
        self.report.be.inputbox(ui_name=self.report.el['inputbox ip_sla_keep_alive_interval'], ignore_hidden=True, section=self.report.el['text ip_sla_rule'], axes='following-sibling').set(ip_sla_keep_alive_interval_ui)
        self.report.be.inputbox(ui_name=self.report.el['inputbox ip_sla_up_threshold'], ignore_hidden=True, section=self.report.el['text ip_sla_rule'], axes='following-sibling').set(ip_sla_up_threshold_ui)
        self.report.be.inputbox(ui_name=self.report.el['inputbox ip_sla_down_threshold'], ignore_hidden=True, section=self.report.el['text ip_sla_rule'], axes='following-sibling').set(ip_sla_down_threshold_ui)
        self.report.be.inputbox(ui_name=self.report.el['inputbox ip_sla_interval'], ignore_hidden=True, section=self.report.el['text ip_sla_rule'], axes='following-sibling').set(ip_sla_interval_ui)

        self.report.be.button(ui_name=self.report.el['button save'], ignore_hidden=True, section=self.report.el['text ip_sla_rule']).click()

        rest_data = getGmsRestSession(GmsRestURL.GMS_IPSLA)
        self.step.genInfo("%s=====."%rest_data)

        assert_equal(rest_data["destination"], ip_sla_rule_ui)
        assert_equal(str(rest_data["keepAliveInterval"]).strip(), str(ip_sla_keep_alive_interval_ui))
        assert_equal(str(rest_data["upThreshold"]).strip(), str(ip_sla_up_threshold_ui))
        assert_equal(str(rest_data["downThreshold"]).strip(), str(ip_sla_down_threshold_ui))
        assert_equal(str(rest_data["interval"]).strip(), str(ip_sla_interval_ui))

    def tearDown(self):
        try:
            postGmsRestSession(GmsRestURL.GMS_IPSLA,self.default_data)
            #self.report.be.button(ui_name=self.report.el['button close'], ignore_hidden=True, section=self.report.el['text break_out_primary_backup']).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
