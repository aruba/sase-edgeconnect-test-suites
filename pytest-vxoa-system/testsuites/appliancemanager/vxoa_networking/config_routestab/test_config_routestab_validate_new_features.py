import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_validate_new_features
]
class TestConfigRoutesTabValidateNewFeatures(unittest.TestCase):
    """
    Vxoa-42111: Purpose: validation for new features 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_validate_new_features(self):
        self.page = ConfRoutesTab()
        large_neg = random.randint(4294967295,6666666666)
        less_neg = random.randint(-100,-1)
        right_metric = random.randint(0,42949)
        self.num = genRandomChar(str_type = "alphabet",length=6)
        self.char = genRandomChar("spec_char", 8)

        self.step.genStep('verify "Redistribute OSPF routes to Ecorg peers"')
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_osp'],num=6).set(True)
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox def_two_metric']).is_enabled())
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox def_filter']).is_enabled())
        
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_osp'],num=6).set(False)
        assert_false(self.page.be.inputbox(ui_name=self.page.el['inputbox def_two_metric']).is_enabled())
        assert_false(self.page.be.inputbox(ui_name=self.page.el['inputbox def_filter']).is_enabled())
        
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_osp'],num=6).set(True)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_two_metric']).set(self.num)
        assert_true(self.page.be.text(ui_name=self.page.el['text metric_num']).is_displayed())
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_two_metric']).set(right_metric)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_two_metric']).set(large_neg)
        assert_true(self.page.be.text(ui_name=self.page.el['text metric_num']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_two_metric']).set(right_metric)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_two_metric']).set(less_neg)
        assert_true(self.page.be.text(ui_name=self.page.el['text metric_num']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_two_metric']).set(self.char)
        assert_true(self.page.be.text(ui_name=self.page.el['text metric_num']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_two_metric']).set(right_metric)

        self.step.genStep("verify 'Filter Tag'")
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_filter'],num=2).set(self.num)
        assert_true(self.page.be.text(ui_name=self.page.el['text filter_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_filter'],num=2).set(right_metric)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_filter'],num=2).set(large_neg)
        assert_true(self.page.be.text(ui_name=self.page.el['text filter_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_filter'],num=2).set(less_neg)
        assert_true(self.page.be.text(ui_name=self.page.el['text filter_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_filter'],num=2).set(self.char)
        assert_true(self.page.be.text(ui_name=self.page.el['text filter_error']).is_displayed())

        self.page.be.checkbox(ui_name=self.page.el['checkbox def_osp'],num=6).set(False)
        assert_false(self.page.be.text(ui_name=self.page.el['text filter_error']).is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

