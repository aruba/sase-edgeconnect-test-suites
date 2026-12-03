import pytest
from api.common.apmgm_dependency import *
from selenium.webdriver.common.keys import Keys

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.thresholdcrossingalerts,
    pytest.mark.test_thresholdcrossingalerts_validation
]
class TestThresholdCrossingAlertsValidation(unittest.TestCase):
    """
    Validation for every entries in TCA page
    author: llei
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = Thresholdcrossingalerts()
        self.msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'], comment='Global Message')
    
    def __validation_invalid(self, entry, entryValues, message):
        self.entry_val_orig = {entry: entryValues}
        self.page.tb.set(row=self.page.el['text lanside'], value=self.entry_val_orig)
        time.sleep(2)
        assert_true(self.msg_bar.is_displayed())
        assert_equal(self.msg_bar.text, message)
    
    def test_thresholdcrossingalerts_validation(self):
        orig_table = self.page.tb.data()
        self.record_before = [x for x in orig_table if self.page.el['text lanside']  in x]
        invalichar1 =  genRandomChar(str_type = "alphabet",length=10)
        invalichar2 =  genRandomChar(str_type = "spec_char",length=10)
        rr = int(re.match(r'^(\d+)',self.record_before[0][1]).group(1))
        rc = int(re.match(r'^(\d+)',self.record_before[0][2]).group(1))
        rt = int(self.record_before[0][3])
        fr = int(re.match(r'^(\d+)',self.record_before[0][5]).group(1))
        fc = int(re.match(r'^(\d+)',self.record_before[0][6]).group(1))
        ft = int(self.record_before[0][7])
        
        self.step.genStep("Input some invalid values for Rising-Raise")
        
        entry = self.page.el['table hdr_rising_raise']
        entryValues = invalichar1
        message = self.page.el['text invalid_rr']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.page.el['text invalid_empty']
        self.__validation_invalid(entry, entryValues, message)
        self.page.tb.set(row=self.page.el['text lanside'], value={self.page.el['table hdr_rising_raise']: rr})
        
        self.step.genStep("Input some invalid values for Rising-Clear")
        entry = self.page.el['table hdr_rising_clear']
        entryValues = invalichar1
        message = self.page.el['text invalid_rr']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.page.el['text invalid_empty']
        self.__validation_invalid(entry, entryValues, message)
        self.page.tb.set(row=self.page.el['text lanside'], value={self.page.el['table hdr_rising_clear']: rc})
        
        self.step.genStep("Input some invalid values for Rising-Times to Trigger")
        entry = self.page.el['table hdr_rising_times_to_trigger']
        entryValues = invalichar1
        message = self.page.el['text invalid_tt']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.page.el['text invalid_empty_rt']
        self.__validation_invalid(entry, entryValues, message)
        self.page.tb.set(row=self.page.el['text lanside'], value={self.page.el['table hdr_rising_times_to_trigger']: rt})
        
        self.step.genStep("Input some invalid values for Falling-Raise")
        entry = self.page.el['table hdr_falling_raise']
        entryValues = invalichar1
        message = self.page.el['text invalid_rr']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.page.el['text invalid_empty']
        self.__validation_invalid(entry, entryValues, message)
        self.page.tb.set(row=self.page.el['text lanside'], value={self.page.el['table hdr_falling_raise']: fr})
        
        self.step.genStep("Input some invalid values for Falling-Clear")
        entry = self.page.el['table hdr_falling_clear']
        entryValues = invalichar1
        message = self.page.el['text invalid_rr']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.page.el['text invalid_empty']
        self.__validation_invalid(entry, entryValues, message)
        self.page.tb.set(row=self.page.el['text lanside'], value={self.page.el['table hdr_falling_clear']: fc})
        
        self.step.genStep("Input some invalid values for Falling-Times to Trigger")
        entry = self.page.el['table hdr_falling_times_to_trigger']
        entryValues = invalichar1
        message = self.page.el['text invalid_tt']
        self.__validation_invalid(entry, entryValues, message)
        entryValues = invalichar2
        self.__validation_invalid(entry, entryValues, message)
        entryValues = '\ue003'
        message = self.page.el['text invalid_empty_rt']
        self.__validation_invalid(entry, entryValues, message)
        self.page.tb.set(row=self.page.el['text lanside'], value={self.page.el['table hdr_falling_times_to_trigger']: ft})
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

