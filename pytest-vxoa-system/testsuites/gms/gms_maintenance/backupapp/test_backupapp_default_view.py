import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.backupapp,
    pytest.mark.TestBackupappDefaultView,
    pytest.mark.sanity_test
]
class TestBackupappDefaultView(unittest.TestCase):
    """
    Verify the default view of bacup appliance tab.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        time.sleep(30)
         
    def test_BackupappDefaultView(self):
        self.report=BackupApp()
        
        self.step.genStep('Open the backup dialog window.')
        self.report.openBackupDlg()
        
        self.el_section = self.report.be.icon(attr=self.report.elb['icon whole'],ignore_hidden=True).xpath
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.elb,'button','inputbox').items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            auto_set = self.report.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
            assert_true(auto_set.is_displayed() and auto_set.is_enabled())

        assert_true(self.report.be.text(ui_name=self.report.elb['section backup']).is_displayed())
        
        self.step.genStep("Verify table header is correct.")
        exp_hdr = list(self.report.be.dict_filter(self.report.elb, ['table ']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
   
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.elb['button close'],section=self.el_section).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
