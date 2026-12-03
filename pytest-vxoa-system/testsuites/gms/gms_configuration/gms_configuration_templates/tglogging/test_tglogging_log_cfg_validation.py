import pytest
from api.common.gms_dependency import *
import random
from api.common.table import Table as NewStyleTable

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tglogging,
    pytest.mark.test_tglogging_log_cfg_validation
]
class TestTGLoggingLogCfgValidation(unittest.TestCase):
    """
    Negative Validations of "Log configuration".
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg.switchTemplate(self.tg.be.el['gms_templates']['link tn_logging'])
        self.el = self.tg.be.el['gms_templates_logging']
        self.loc_logging = self.tg.be.icon(attr=self.el['icon logging']).xpath

    def test_TGLoggingLogCfgValidation(self):
        
        valid_range = [int(self.drive_data['file_size_min'][0]), int(self.drive_data['file_size_max'][0])]
        neg_values = negValue("number", valid_range=valid_range)
        neg_values.append('\ue00d')
        float_value = float(str(random.randint(valid_range[0], valid_range[1]-1)) + '.' + str(random.randint(1, 9)))
        neg_values.append(float_value)
        element = self.tg.be.inputbox(ui_name=self.el['inputbox log_cfg_file_size'], axes="following-sibling", section=self.loc_logging)
        for val in neg_values:
            self.step.genStep("Set web elements '%s' with negative value '%s'." % (self.el['inputbox log_cfg_file_size'], val))
            if isinstance(val, float):
                element.set(str(val) + '\ue007')
                time.sleep(1)
                assert_true(self.tg.be.text(ui_name=self.el['text err_msg_cfg_file_size']).is_displayed())
                continue
            
            if not isinstance(val, str) and not isinstance(val, str) and not isinstance(val, float) and val < valid_range[0]:
                element.set(str(val) + '\ue007')
                time.sleep(1)
                assert_true(self.tg.be.text(ui_name=self.el['text err_msg_greater_than'] % valid_range[0]).is_displayed())
                continue
            if not isinstance(val, str) and not isinstance(val, str) and not isinstance(val, float) and val > valid_range[1]:
                element.set(str(val) + '\ue007')
                time.sleep(1)
                assert_true(self.tg.be.text(ui_name=self.el['text err_msg_less_than'] % valid_range[1]).is_displayed())
                continue
            element.set(val + '\ue007')
            time.sleep(1)
            assert_true(self.tg.be.text(ui_name=self.el['text err_msg_cfg_file_size']).is_displayed())
        
        element.set(random.randint(valid_range[0], valid_range[1]))
        valid_range = [int(self.drive_data['keep_num_min'][0]), int(self.drive_data['keep_num_max'][0])]
        neg_values = negValue("number", valid_range=valid_range)
        neg_values.append('\ue00d')
        float_value = float(str(random.randint(valid_range[0], valid_range[1]-1)) + '.' + str(random.randint(1, 9)))
        neg_values.append(float_value)
        element = self.tg.be.inputbox(ui_name=self.el['inputbox log_cfg_keep_num'], axes="following-sibling", section=self.loc_logging)
        for val in neg_values:
            self.step.genStep("Set web elements '%s' with negative value '%s'." % (self.el['inputbox log_cfg_keep_num'], val))
            if isinstance(val, float):
                element.set(str(val) + '\ue007')
                time.sleep(1)
                assert_true(self.tg.be.text(ui_name=self.el['text err_msg_cfg_keep_num']).is_displayed())
                continue


            if not isinstance(val, str) and not isinstance(val, str) and not isinstance(val, float) and val < valid_range[0]:
                element.set(str(val) + '\ue007')
                time.sleep(1)
                assert_equal(self.tg.be.icon(attr=self.el['icon err_msg'], num=2).text, self.el['text err_msg_greater_than'] % valid_range[0])
                continue
            if not isinstance(val, str) and not isinstance(val, str) and not isinstance(val, float) and val > valid_range[1]:
                element.set(str(val) + '\ue007')
                time.sleep(1)
                assert_equal(self.tg.be.icon(attr=self.el['icon err_msg'], num=2).text, self.el['text err_msg_less_than'] % valid_range[1])
                continue
            
            element.set(val + '\ue007')
            time.sleep(1)
            assert_true(self.tg.be.text(ui_name=self.el['text err_msg_cfg_keep_num']).is_displayed())
        

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
