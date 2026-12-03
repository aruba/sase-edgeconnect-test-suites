import pytest
from api.common.gms_dependency import *
import random
from api.common.table import Table as NewStyleTable

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tglogging,
    pytest.mark.test_tglogging_default_view,
    pytest.mark.sanity_test
]
class TestTGLoggingDefaultView(unittest.TestCase):
    """
    Verify the default view of web 'Logging' is right.
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.group_name = genRandomChar(str_type="alphabet", length=8)
        self.tg.addTempGroup(self.group_name)
        time.sleep(10)
        
    def test_TGLoggingDefaultView(self):
        el = self.tg.be.el['gms_templates_logging']
        self.step.genStep("Switch to '%s' template" % self.tg.be.el['gms_templates']['link tn_logging'])
        self.tg.switchTemplate(self.tg.be.el['gms_templates']['link tn_logging'])
        temp_content = self.tg.be.icon(attr=self.tg.be.el['gms_templates']['icon temp_content'], comment='Template Content').xpath
        loc_logging = self.tg.be.icon(attr=el['icon logging']).xpath
        
        self.step.genStep("Verify web elements are displayed.")
        
        self.step.genInfo("Verify Title '%s' element." % el['text ui_title'])
        assert_true(self.tg.be.text(ui_name=el['text ui_title'], section=temp_content).is_displayed())
        self.step.genInfo("Verify Button '%s' element." % el['button add'])
        assert_true(self.tg.be.button(ui_name=el['button add'], section=loc_logging).is_displayed())
        assert_true(self.tg.be.button(ui_name=el['button add'], section=loc_logging).is_enabled())
        
        for key,val in list(self.tg.be.dict_filter(el,['text log_']).items()):
            self.step.genInfo("Verify Text '%s' element." % val)
            assert_true(self.tg.be.auto_detect(element_type=key, ui_name=val, section=loc_logging).is_displayed())
        
        for key,val in list(self.tg.be.dict_filter(el,['inputbox']).items()):
            self.step.genInfo("Verify InputBox '%s' element." % val)
            assert_true(self.tg.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling", section=loc_logging).is_displayed())
        
        for key,val in list(self.tg.be.dict_filter(el,['select']).items()):
            self.step.genInfo("Verify Select '%s' element." % val)
            assert_true(self.tg.be.auto_detect(element_type=key,ui_name=val, section=loc_logging, axes="following-sibling").is_displayed())
        
        self.step.genStep("Verify the default value of %s" % el['select log_cfg_min_severity'])
        assert_equal(self.tg.be.select(ui_name=el['select log_cfg_min_severity'], axes="following-sibling", section=loc_logging).value, self.drive_data['min_severity_default'][0])
        
        self.step.genStep("Verify the default value of %s" % el['inputbox log_cfg_file_size'])
        assert_equal(self.tg.be.inputbox(ui_name=el['inputbox log_cfg_file_size'], axes="following-sibling", section=loc_logging).value, self.drive_data['file_size_default'][0])
        
        self.step.genStep("Verify the default value of %s" % el['inputbox log_cfg_keep_num'])
        assert_equal(self.tg.be.inputbox(ui_name=el['inputbox log_cfg_keep_num'], axes="following-sibling", section=loc_logging).value, self.drive_data['keep_num_default'][0])

        self.step.genStep("Verify the default value of %s" % el['select log_fac_system'])
        assert_equal(self.tg.be.select(ui_name=el['select log_fac_system'], axes="following-sibling", section=loc_logging).value, self.drive_data['system_default'][0])
        
        self.step.genStep("Verify the default value of %s" % el['select log_fac_audit'])
        assert_equal(self.tg.be.select(ui_name=el['select log_fac_audit'], axes="following-sibling", section=loc_logging).value, self.drive_data['audit_default'][0])

        self.step.genStep("Verify the default value of %s" % el['select log_fac_flow'])
        assert_equal(self.tg.be.select(ui_name=el['select log_fac_flow'], axes="following-sibling", section=loc_logging).value, self.drive_data['flow_default'][0])

        
        table_header = list(self.tg.be.dict_filter(el,['table hdr_']).values())
        self.step.genInfo("Verify Table Header %s element." % table_header)
        table = NewStyleTable()
        self.step.genInfo("Table Header: %s" % table.header)
        assert_equal(table_header.sort(), table.header.sort())
        assert_equal([], table.data())

    def tearDown(self):
        try:
            self.tg.delTempGroup(groupnames=self.group_name)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
