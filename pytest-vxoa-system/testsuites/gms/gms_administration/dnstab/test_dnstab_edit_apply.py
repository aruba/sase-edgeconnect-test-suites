import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_edit_apply
]
class TestDnsTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in DNS tab works well.
    author: llei
    """
    def init(self):
        self.report = DnsTab()
        self.report.vel = self.report.be.el['vxoa_admin_dns']

    def config(self):
        self.primary = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_ns_pri_dns'], section=self.edit_section)
        self.secondary = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_ns_sec_dns'], section=self.edit_section)
        self.tertiary = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_ns_ter_dns'], section=self.edit_section)
        self.add = self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.edit_section)
        self.report.vtb = self.report.tb(table=self.edit_section)

        primary = genIpAddr()[0]
        secondary = genIpAddr()[0]
        tertiary = genIpAddr()[0]
        do_name = genRandomChar('alphabet', 8)
        self.primary.set(primary)
        self.secondary.set(secondary)
        self.tertiary.set(tertiary)
        self.add.click()
        self.report.vtb.set(value=[do_name])

        self.conf_settings = [self.app_name, primary, secondary, tertiary, do_name]
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(30)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox def_ns_pri_dns'], section=self.edit_section).set("")
        self.report.be.inputbox(ui_name=self.report.vel['inputbox def_ns_sec_dns'], section=self.edit_section).set("")
        self.report.be.inputbox(ui_name=self.report.vel['inputbox def_ns_ter_dns'], section=self.edit_section).set("")
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_DnsTabEditApply(self):
        self.gmsEditApplyTemp()
