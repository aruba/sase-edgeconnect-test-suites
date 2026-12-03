import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.test_tcatab_edit_apply
]
class TestTcaTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in TCA tab works well.
    author: llei
    """
    def init(self):
        self.report = TCATab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_threshold_crossing_alert'].items()))

    def config(self):
        self.step.genStep("Get the old data")
        self.report.vtb = self.report.tb(table=self.edit_section)
        orig_table = self.report.vtb.data()
        self.record_before = [x for x in orig_table if self.report.vel['text lanside']  in x]

        rt = str(random.randint(1,100))
        fr = str(random.randint(1,100000))
        rr = str(random.randint(100000,200000))
        enabled = random.choice([True, False])
        self.report.vtb.set(row=2, value=[None, rr, rr, rt, enabled, fr, fr, rt, enabled])
        self.conf_settings = [self.app_name, self.report.vel['text lanside'], rr+' kbps', rr+' kbps', rt, 'Yes' if enabled else 'No', fr+' kbps', fr+' kbps', rt, 'Yes' if enabled else 'No']

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.entry_val_orig = {self.report.vel['table hdr_rising_raise']: self.record_before[0][1].split(' ')[0],
                                    self.report.vel['table hdr_rising_clear']: self.record_before[0][2].split(' ')[0],
                                    self.report.vel['table hdr_rising_times_to_trigger']: self.record_before[0][3],
                                    self.report.vel['table hdr_rising_enabled']: self.record_before[0][4],
                                    self.report.vel['table hdr_falling_raise']: self.record_before[0][5].split(' ')[0],
                                    self.report.vel['table hdr_falling_clear']: self.record_before[0][6].split(' ')[0],
                                    self.report.vel['table hdr_falling_times_to_trigger']: self.record_before[0][7],
                                    self.report.vel['table hdr_falling_enabled']: self.record_before[0][8]}
        self.report.vtb.set(row=self.report.vel['text lanside'], value=self.entry_val_orig)
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click()
        self.report.waitWaitingDialogInvisiable()

    def test_udaTabEditApply(self):
        self.gmsEditApplyTemp()
