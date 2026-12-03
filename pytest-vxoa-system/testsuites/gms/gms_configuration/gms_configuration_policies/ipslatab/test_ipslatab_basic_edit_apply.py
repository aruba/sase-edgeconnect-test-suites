import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.ipslatab,
    pytest.mark.test_ipslatab_edit_apply
]
class TestipslatabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in IP SLA tab works well.
    author: llei
    """
    def init(self):
        self.report = IpslaTab()
        self.report.vel = self.report.be.el['vxoa_conf_ipsla']
        self.values = self.drive_data['values']

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.edit_section).click(3)
        self.report.be.select(ui_name=self.report.vel['select monitor'], section=self.report.vel['section add_ipsla']).set(self.values[0])
        time.sleep(10)
        self.report.waitWaitingDialogInvisiable()
        self.report.be.select(ui_name=self.report.vel['select interface'], section=self.report.be.icon(attr=self.report.vel['icon monitor']).xpath).set(self.values[1])
        #self.report.be.inputbox(ui_name=self.report.vel['inputbox interval'], section=self.report.vel['section add_ipsla']).set(self.values[2])
        self.report.be.select(ui_name=self.report.vel['select down_act'], section=self.report.vel['section add_ipsla']).set(self.values[3])
        self.report.be.select(ui_name=self.report.vel['select up_act'], section=self.report.vel['section add_ipsla']).set(self.values[4])
        self.report.be.textarea(ui_name=self.report.vel['textarea comment'], section=self.report.vel['section add_ipsla']).set(self.values[5])
        self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.report.vel['section add_ipsla']).click(2)
        self.conf_settings = 'add ipsla'

    def verify(self):
        self.ui_rep = self.report.tb.data(columns=self.columns,included=False)[0]
        assert_true(self.values[3] in self.ui_rep)
        assert_true(self.values[5] in self.ui_rep)

    def restore(self):
        self.report.tb.select(row=1, column=self.report.vel['table hdr_edit'], click=10)
        time.sleep(10)
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_ipslatabEditApply(self):
        self.gmsEditApplyTemp()
