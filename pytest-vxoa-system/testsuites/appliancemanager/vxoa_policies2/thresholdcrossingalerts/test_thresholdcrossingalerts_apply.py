import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.thresholdcrossingalerts,
    pytest.mark.test_thresholdcrossingalerts_apply
]
class TestThresholdCrossingAlertsApply(unittest.TestCase):
    """
    Verify functionality of 'Apply' button in TCA
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_thresholdcrossingalerts_apply(self):
        self.page = Thresholdcrossingalerts()
        self.step.genStep("Verify the status of 'apply' button before changes")
        assert_false(self.page.be.button(ui_name=self.page.el['button def_apply']).is_enabled())
        orig_table = self.page.tb.data()
        self.record_before = [x for x in orig_table if self.page.el['text lanside']  in x]
        
        self.step.genStep("Change settings and verify the status of 'apply' button has been changed")
        rt = str(random.randint(1,100))
        fr = str(random.randint(1,100000))
        rr = str(random.randint(100000,200000))
        self.entry_val_orig = {self.page.el['table hdr_rising_raise']: rr,
                                self.page.el['table hdr_rising_clear']: fr,
                                self.page.el['table hdr_rising_times_to_trigger']: rt,
                                self.page.el['table hdr_rising_enabled']: True,
                                self.page.el['table hdr_falling_raise']: fr,
                                self.page.el['table hdr_falling_clear']: rr,
                                self.page.el['table hdr_falling_times_to_trigger']: rt,
                                self.page.el['table hdr_falling_enabled']: True}
        self.page.tb.set(row=self.page.el['text lanside'], value=self.entry_val_orig)
        assert_true(self.page.be.button(ui_name=self.page.el['button def_apply']).is_enabled())
        
        self.step.genStep('Click Apply button. message:%s is displayed' % self.page.el['text save_successful_msg'])
        self.page.be.button(ui_name=self.page.el['button def_apply']).click()
        self.page.waitWaitingDialogInvisiable()
        assert_true(self.page.be.text(ui_name=self.page.el['text save_successful_msg']).is_displayed())
        assert_false(self.page.be.button(ui_name=self.page.el['button def_apply']).is_enabled())
        
        self.step.genStep("Verify the data has been changed in UI")
        exp_table = self.page.tb.data()
        unit = self.record_before[0][1].split(' ')[1]
        record_after = [[self.page.el['text lanside'],str(rr)+" "+unit,str(fr)+" "+unit,rt,True,str(fr)+" "+unit,str(rr)+" "+unit,rt,True]]
        assert_true(assertModified(orig_table, exp_table, self.record_before, record_after))
        
        self.step.genStep("Verify the data equal to rest data")
        rest1 = applianceGet(RestURL.TCA_SYSTEM, 'no')
        rest_data = self.page.parseTCARest(rest1)
        assert_true(assertRecordsEqual(exp_table, rest_data))
    
    def tearDown(self):
        try:
            """
            self.record_before===[[u'LAN-side receive throughput', u'200000 kbps', u'200000 kbps', u'3', True, u'20000 kbps', u'200000 kbps', u'3', True]]
            """
            self.entry_val_orig = {self.page.el['table hdr_rising_raise']: self.record_before[0][1].split(' ')[0],
                                    self.page.el['table hdr_rising_clear']: self.record_before[0][2].split(' ')[0],
                                    self.page.el['table hdr_rising_times_to_trigger']: self.record_before[0][3],
                                    self.page.el['table hdr_rising_enabled']: self.record_before[0][4],
                                    self.page.el['table hdr_falling_raise']: self.record_before[0][5].split(' ')[0],
                                    self.page.el['table hdr_falling_clear']: self.record_before[0][6].split(' ')[0],
                                    self.page.el['table hdr_falling_times_to_trigger']: self.record_before[0][7],
                                    self.page.el['table hdr_falling_enabled']: self.record_before[0][8]}
            self.page.tb.set(row=self.page.el['text lanside'], value=self.entry_val_orig)
            self.page.be.button(ui_name=self.page.el['button def_apply']).click()
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
    
