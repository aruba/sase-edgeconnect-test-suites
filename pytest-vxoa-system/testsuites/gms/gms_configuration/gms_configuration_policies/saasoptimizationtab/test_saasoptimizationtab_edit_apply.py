import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_edit_apply
]
class TestsaasoptimizationTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in saasoptimization tab works well.
    author: llei
    """
    def init(self):
        self.report = SaasoptimizationTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_saasopt'].items()))

    def config(self):
        self.report.be.checkbox(ui_name=self.report.vel['checkbox def_enable_saas_opt'], section=self.edit_section).set(True)
        #self.report.be.inputbox(ui_name=self.report.vel['inputbox def_rtt_calc_int'], section=self.edit_section).set(random.randint(1,1440))
        self.conf_settings = [self.app_name, 'Adobe', 'No', 'No', '10', 'adobe.com']
        self.step.genInfo('self.conf_settings ====== "%s"' % self.conf_settings)

    def verify(self):
        self.step.genStep("Verify the table data is correct")
        rest1 = applianceGet(self.report.rest, other_app='no')
        self.app1 = ApMgmGlobals.getAppliance()
        rest_config = [[self.app1['name'].upper(),rest1]]
        self.ap_rst = self.report.parseNeConfig(rest_config)
        self.getUIReport()
        #self.ui_rep = self.report.tb.data(columns=self.columns,included=False)
        #self.ui_rep = self.report.tb.data(columns=self.report.be.dict_filter(self.report.el,'table edit').values(), included=False)
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))

    def getUIReport(self):
        time.sleep(2)
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table edit']],included=False)
        for data in self.ui_rep:
            data[4] = data[4].split()[0]
            data[5] = ", ".join(sorted(data[5].split(', ')))

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.be.checkbox(ui_name=self.report.vel['checkbox def_enable_saas_opt'], section=self.edit_section).set(False)
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_saasoptimizationTabEditApply(self):
        self.gmsEditApplyTemp()
