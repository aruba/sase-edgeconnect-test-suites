import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_udatab_edit_apply
]
class TestUdaTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in uda tab works well.
    author: llei
    """
    def init(self):
        self.report = UDATab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_app_user_defined'].items()))

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click(1)
        self.conf_settings = [self.app_name, '10', 'app10', 'ip', '0.0.0.0/0', '0.0.0.0/0', '0', '0','any','any']

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_udaTabEditApply(self):
        self.gmsEditApplyTemp()
