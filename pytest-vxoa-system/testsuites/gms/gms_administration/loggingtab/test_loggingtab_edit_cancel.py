import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.test_loggingtab_edit_cancel
]
class TestLoggingTabEditCancel(GmsEditCancelTemp, unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in logging report works well.
    author: yizhang
    """

    def init(self):
        self.report = LoggingTab()
        self.report.vel = self.report.be.el['vxoa_support_log_set']

    def extra(self):
        self.log_section_cfg = self.report.be.icon(attr=self.report.vel['section log_section_cfg']).xpath
        self.log_section_fac = self.report.be.icon(attr=self.report.vel['section log_section_fac']).xpath
        self.log_section_receiver = self.report.be.icon(attr=self.report.vel['section log_section_receiver']).xpath

        self.min_level = self.report.be.select(ui_name=self.report.vel['text log_cfg_min_level'], section=self.log_section_cfg)
        self.max_size = self.report.be.inputbox(ui_name=self.report.vel['text log_cfg_max_size'], section=self.log_section_cfg)
        self.keep_num = self.report.be.inputbox(ui_name=self.report.vel['text log_cfg_keep_num'], section=self.log_section_cfg)

        self.fac_system = self.report.be.select(ui_name=self.report.vel['text log_fac_system'], section=self.log_section_fac)
        self.fac_audit = self.report.be.select(ui_name=self.report.vel['text log_fac_audit'], section=self.log_section_fac)
        self.fac_flow = self.report.be.select(ui_name=self.report.vel['text log_fac_flow'], section=self.log_section_fac)

        self.report.vtb = self.report.tb(table=self.log_section_receiver)

    def config(self):
        self.min_level.set(random.choice(self.min_level.options))
        self.max_size.set(20)
        self.keep_num.set(20)

        self.fac_flow.set(random.choice(self.fac_flow.options))
        self.fac_system.set(random.choice(self.fac_system.options))
        self.fac_audit.set(random.choice(self.fac_audit.options))

        self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.log_section_receiver).click()
        self.report.vtb.set(value={self.report.vel['table hdr_rcv']: (lab_credentials.get('ip_3022')), self.report.vel['table hdr_min']: '', self.report.vel['table hdr_fac']: ''})
    def getSettings(self):
        settings = []

        settings.append(self.min_level.value)
        settings.append(self.max_size.value)
        settings.append(self.keep_num.value)

        settings.append(self.fac_system.value)
        settings.append(self.fac_audit.value)
        settings.append(self.fac_flow.value)

        settings.append(self.report.vtb.data())

        return settings

    def test_LoggingTabEditCancel(self):
        self.gmsEditCancelTemp()