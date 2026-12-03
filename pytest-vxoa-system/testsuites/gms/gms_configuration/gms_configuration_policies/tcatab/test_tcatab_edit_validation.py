import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.test_tcatab_edit_validation
]
class TestTcaTabEditValidation(unittest.TestCase):
    """
    Validation for every entries in TCA edit page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.tree.select(self.appliance_1)
        self.menu = Menu()
        self.report = TCATab()
        self.common_el = self.report.be.el['common_element']
        self.report.vel=self.report.be.el['vxoa_conf_threshold_crossing_alert']
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def __validation_invalid(self, entry, entryValues, message):
        self.entry_val_orig = {entry: entryValues}
        self.report.vtb.set(row=self.report.vel['text lanside'], value=self.entry_val_orig)
        time.sleep(2)
        assert_true(self.msg_bar.is_displayed())
        assert_equal(self.msg_bar.text, message)
        
    def test_TcaTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.report.vtb = self.report.tb(table=self.edit_section)
        orig_table = self.report.vtb.data()
        self.msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment='Global Message')
        self.record_before = [x for x in orig_table if self.report.vel['text lanside']  in x]
        invalichar1 =  genRandomChar(str_type = "alphabet",length=10)
        invalichar2 =  genRandomChar(str_type = "spec_char",length=10)
        rr = int(re.match(r'^(\d+)',self.record_before[0][1]).group(1))
        rc = int(re.match(r'^(\d+)',self.record_before[0][2]).group(1))
        rt = int(self.record_before[0][3])
        fr = int(re.match(r'^(\d+)',self.record_before[0][5]).group(1))
        fc = int(re.match(r'^(\d+)',self.record_before[0][6]).group(1))
        ft = int(self.record_before[0][7])
        
        self.step.genStep("Input some invalid values for Rising-Raise")
        
        entry = self.report.vel['table hdr_rising_raise']
        entryValues = invalichar1
        message = self.report.vel['text invalid_rr']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.report.vel['text invalid_empty']
        self.__validation_invalid(entry, entryValues, message)
        self.report.vtb.set(row=self.report.vel['text lanside'], value={self.report.vel['table hdr_rising_raise']: rr})
        
        self.step.genStep("Input some invalid values for Rising-Clear")
        entry = self.report.vel['table hdr_rising_clear']
        entryValues = invalichar1
        message = self.report.vel['text invalid_rr']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.report.vel['text invalid_empty']
        self.__validation_invalid(entry, entryValues, message)
        self.report.vtb.set(row=self.report.vel['text lanside'], value={self.report.vel['table hdr_rising_clear']: rc})
        
        self.step.genStep("Input some invalid values for Rising-Times to Trigger")
        entry = self.report.vel['table hdr_rising_times_to_trigger']
        entryValues = invalichar1
        message = self.report.vel['text invalid_tt']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.report.vel['text invalid_empty_rt']
        self.__validation_invalid(entry, entryValues, message)
        self.report.vtb.set(row=self.report.vel['text lanside'], value={self.report.vel['table hdr_rising_times_to_trigger']: rt})
        
        self.step.genStep("Input some invalid values for Falling-Raise")
        entry = self.report.vel['table hdr_falling_raise']
        entryValues = invalichar1
        message = self.report.vel['text invalid_rr']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.report.vel['text invalid_empty']
        self.__validation_invalid(entry, entryValues, message)
        self.report.vtb.set(row=self.report.vel['text lanside'], value={self.report.vel['table hdr_falling_raise']: fr})
        
        self.step.genStep("Input some invalid values for Falling-Clear")
        entry = self.report.vel['table hdr_falling_clear']
        entryValues = invalichar1
        message = self.report.vel['text invalid_rr']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.report.vel['text invalid_empty']
        self.__validation_invalid(entry, entryValues, message)
        self.report.vtb.set(row=self.report.vel['text lanside'], value={self.report.vel['table hdr_falling_clear']: fc})
        
        self.step.genStep("Input some invalid values for Falling-Times to Trigger")
        entry = self.report.vel['table hdr_falling_times_to_trigger']
        entryValues = invalichar1
        message = self.report.vel['text invalid_tt']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.report.vel['text invalid_empty_rt']
        self.__validation_invalid(entry, entryValues, message)
        self.report.vtb.set(row=self.report.vel['text lanside'], value={self.report.vel['table hdr_falling_times_to_trigger']: ft})
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
