import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.thresholdcrossingalerts,
    pytest.mark.test_thresholdcrossingalerts_relationship
]
class TestThresholdCrossingAlertsRelationship(unittest.TestCase):
    """
    Verify Raising Raise & Raising Clear, Falling Raise & Falling Clear Validations
    author: llei
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = Thresholdcrossingalerts()
  
    def test_thresholdcrossingalerts_relationship(self):
        #Rising-Clear	<=	Rising-Raise
        self.step.genStep("Verify  Rising-Clear	<=	Rising-Raise")
        orig_table_list = self.page.tb.data(columns=[self.page.el['table hdr_name'],self.page.el['table hdr_rising_raise'],self.page.el['table hdr_rising_clear']])
       
        for i in range(0, len(orig_table_list)):
            if self.page.tb.select(column=self.page.el['table hdr_rising_raise'],row=orig_table_list[i][0])['editable']:
                rr = int(re.match(r'^(\d+)',orig_table_list[i][1]).group(1))
                rc = int(re.match(r'^(\d+)',orig_table_list[i][2]).group(1))
                rr_value = str(random.randint(1,rc-1))
                self.step.genInfo("Name: %s. Rising-Clear: %s. Rising-Raise: %s." % (orig_table_list[i][0], rc, rr_value))
                self.page.tb.set(value={self.page.el['table hdr_rising_raise']: rr_value})
                self.page.be.button(ui_name=self.page.el['button def_apply']).click()
                self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'],comment='Error Message').is_displayed()
                self.page.tb.set(value={self.page.el['table hdr_rising_raise']: rr})
        
        #Falling-Clear 	>=	Falling-Raise
        self.step.genStep("Verify  Falling-Clear 	>=	Falling-Raise")
        orig_table_list = self.page.tb.data(columns=[self.page.el['table hdr_name'],self.page.el['table hdr_falling_raise'],self.page.el['table hdr_falling_clear']])
        
        for i in range(0, len(orig_table_list)):
            if self.page.tb.select(column=self.page.el['table hdr_falling_raise'],row=orig_table_list[i][0])['editable']:
                fr = int(re.match(r'^(\d+)',orig_table_list[i][1]).group(1))
                fc = int(re.match(r'^(\d+)',orig_table_list[i][2]).group(1))
                if "%" in orig_table_list[i][1]:
                    fr_value = str(random.randint(fc+1,100))
                else:
                    fr_value = str(random.randint(fc+1,10000000))
                self.step.genInfo("Name: %s. Falling-Clear: %s. Falling-Raise: %s." % (orig_table_list[i][0], fc, fr_value))
                self.page.tb.set(value={self.page.el['table hdr_falling_raise']: fr_value})
                self.page.be.button(ui_name=self.page.el['button def_apply']).click()
                self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'],comment='Error Message').is_displayed()
                self.page.tb.set(value={self.page.el['table hdr_falling_raise']: fr})
        
        #Falling Raise 	<=	Rising Clear
        #fc=rr fc >fr > rc --> rr >fr > rc  Falling Raise value must not be greater than the Rising Clear value
        self.step.genStep("Verify  Falling Raise 	<=	Rising Clear")
        orig_table_list = self.page.tb.data(columns=[self.page.el['table hdr_name'],self.page.el['table hdr_rising_raise'],self.page.el['table hdr_rising_clear'],self.page.el['table hdr_falling_raise'],self.page.el['table hdr_falling_clear']])
        
        for i in range(0, len(orig_table_list)):
            if self.page.tb.select(column=self.page.el['table hdr_falling_clear'],row=orig_table_list[i][0])['editable']:
                rr = int(re.match(r'^(\d+)',orig_table_list[i][1]).group(1))
                rc = int(re.match(r'^(\d+)',orig_table_list[i][2]).group(1))
                fr = int(re.match(r'^(\d+)',orig_table_list[i][3]).group(1))
                fc = int(re.match(r'^(\d+)',orig_table_list[i][4]).group(1))
                if rr == rc:
                    rr_value = rr
                else:
                    rr_value = str(random.randint(rc+1,rr))
                self.step.genInfo("Name: %s. Falling Raise: %s. Rising Clear: %s." % (orig_table_list[i][0], rr_value, rc))
                self.page.tb.set(value={self.page.el['table hdr_falling_clear']:rr, self.page.el['table hdr_falling_raise']:rr_value})
                self.page.be.button(ui_name=self.page.el['button def_apply']).click()
                self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'],comment='Error Message').is_displayed()
                self.page.tb.set(value={self.page.el['table hdr_falling_clear']:fc, self.page.el['table hdr_falling_raise']:fr})
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

