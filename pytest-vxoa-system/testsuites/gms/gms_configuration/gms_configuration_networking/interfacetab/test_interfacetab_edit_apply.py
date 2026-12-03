import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_edit_apply
]
class TestInterfaceTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Interface tab works well.
    author: llei
    """
    def init(self):
        self.report = InterfaceTab()
        self.report.vel = self.report.be.el['vxoa_conf_interfaces']

    def config(self):
        self.report.vtb = self.report.tb(table=self.edit_section, index=self.report.vel['table name'])
        mtu = random.randint(700,9000)
        self.report.vtb.set(row='mgmt1', value={self.report.vel['table mtu']:mtu})

        self.conf_settings = [self.app_name, 'mgmt1', 'Down', (lab_credentials.get('ip_2852') + '/16'), '', 'No', '1000Mb/s (auto)', 'full (auto)', str(mtu), 'Unassigned']
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        mtu = '1500'
        self.report.vtb.set(row='mgmt1', value={self.report.vel['table mtu']:mtu})
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_InterfaceTabEditApply(self):
        self.gmsEditApplyTemp()
