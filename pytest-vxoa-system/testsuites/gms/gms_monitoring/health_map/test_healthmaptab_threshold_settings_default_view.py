import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.healthmaptab,
    pytest.mark.test_healthmaptab_threshold_settings_default_view
]
class TestHealthmapTabThresholdSettingsDefaultView(unittest.TestCase):
    """
    sel-1381:Verify the default view of dialog Threshold Settings
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = HealthmapTab()
        Menu().open(self.report.menu_nav[0],self.report.menu_nav[1])
    
    def test_HealthmapTabThresholdSettingsDefaultView(self):
        self.step.genStep("Click on setting icon to open the '%s' dialog." % self.report.el['text ts_title'])
        self.report.be.icon(attr=self.report.el['icon image']).click(3)
        
        self.step.genStep("Verify dialog is displayed.")
        assert_true(self.report.be.icon(attr=self.report.el['icon ts_dialog']).is_displayed())
        
        self.step.genStep("Click on 'X' to close the dialog.")
        self.report.be.icon(attr=self.report.be.el['common_element']['icon dlg_titlebar_close'], ignore_hidden=True).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify dialog is closed.")
        assert_false(self.report.be.icon(attr=self.report.el['icon ts_dialog']).is_displayed())
        
        self.step.genStep("Reopen the dialog.")
        self.report.be.icon(attr=self.report.el['icon image']).click(3)
        
        self.step.genStep("Verify below elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.el,['text ts_', 'checkbox ts_', 'button ts_']).items()):
             self.step.genInfo("Verify '%s' is displayed." % val)
             assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.report.el['text ts_title']).is_displayed())
        
        self.step.genStep("Verify legends and range icons are displayed.")
        for i,setting in enumerate([self.report.el['text ts_packet_loss'], self.report.el['text ts_latency'], self.report.el['text ts_jitter']]):
            self.step.genInfo("Verify '%s' range icon is displayed." % setting)
            assert_true(self.report.be.icon(attr=self.report.el['icon ts_range%s' % i], section=setting, attr_partial=False).is_displayed())
            for legend in self.drive_data['legends%s' % i]:
                self.step.genInfo("Verify '%s' legend '%s' is displayed." % (setting, legend))
                assert_true(self.report.be.text(ui_name=legend, section=setting).is_displayed())
        
        self.step.genStep("Click on button Close.")
        self.report.be.button(ui_name=self.report.el['button ts_close']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify dialog is closed.")
        assert_false(self.report.be.icon(attr=self.report.el['icon ts_dialog']).is_displayed())
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
