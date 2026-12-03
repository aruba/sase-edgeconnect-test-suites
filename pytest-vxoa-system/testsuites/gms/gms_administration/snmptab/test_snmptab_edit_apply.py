import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.test_snmptab_edit_apply
]
class TestSnmptabTabEditApply(GmsEditApplyTemp, unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in snmp tab works well.
    author: llei
    """

    def init(self):
        self.report = SNMPTab()
        self.report.vel = self.report.be.el['vxoa_admin_snmp']
        
    def config(self):
        self.columns = [self.report.el['table edit'],self.report.el['table trap_receiver2'],self.report.el['table trap_receiver3']]
        enable_snmp = True
        enable_snmp_traps = False
        enable_snmp_v1_v2 = True
        enabled_v3_users = genRandomChar('alphabet', 3)
        tr_host = (lab_credentials.get('ip_3022'))
        tr_enabled = False
        tr_version = 'v1'
        self.report.be.checkbox(ui_name=self.report.vel["checkbox enable_snmp"], ignore_hidden=True, section=self.edit_section).set(enable_snmp)
        time.sleep(2)

        self.enable_snmp_traps = self.report.be.checkbox(ui_name=self.report.vel['checkbox enable_snmp_traps'], ignore_hidden=True, section=self.edit_section)
        self.default_trap_community = self.report.be.inputbox(ui_name=self.report.vel['inputbox default_trap_community'], ignore_hidden=True, section=self.edit_section)

        self.enable_snmp_v1_v2 = self.report.be.checkbox(ui_name=self.report.vel['checkbox enable_snmp_v1_v2'], ignore_hidden=True, section=self.edit_section)

        self.report.snmp_v3_table = self.report.tb(self.report.be.icon(attr=self.report.vel['icon v3_table_icon'], ignore_hidden=True).xpath)
        self.report.trap_table = self.report.tb(self.report.be.icon(attr=self.report.vel['icon trap_table_icon'], ignore_hidden=True).xpath)

        button_set = self.report.be.icon(attr=self.common_el['icon btn_set'], section=self.edit_section).xpath
        self.apply_btn = self.report.be.button(ui_name=self.common_el['button apply'], section=button_set)
        self.cancel_btn = self.report.be.button(ui_name=self.common_el['button cancel'], section=button_set)
        self.report.be.checkbox(ui_name=self.report.vel["checkbox enable_snmp"], ignore_hidden=True, section=self.edit_section).set(True)
        time.sleep(2)

        self.enable_snmp_traps.set(enable_snmp_traps)
        self.default_trap_community.set(genRandomChar(None, 6))

        self.enable_snmp_v1_v2.set(enable_snmp_v1_v2)

        self.report.be.button(ui_name=self.report.vel['button add'], section=self.report.be.icon(attr=self.report.vel['icon v3_add']).xpath).click()
        self.report.snmp_v3_table.set(value={self.report.vel['table v3_enabled']: True,
                                             self.report.vel['table v3_username']: enabled_v3_users,
                                             self.report.vel['table v3_auth_type']: '',
                                             self.report.vel['table v3_auth_password']: genRandomChar('alphabet', 10),
                                             self.report.vel['table v3_pri_type']: '',
                                             self.report.vel['table v3_pri_password']: genRandomChar('alphabet', 10)})

        self.report.be.button(ui_name=self.report.vel['button add'], section=self.report.be.icon(attr=self.report.vel['icon addcontain']).xpath).click()
        self.report.trap_table.set(value={self.report.vel['table tr_host']: tr_host,
                                          self.report.vel['table tr_version']: tr_version,
                                          self.report.vel['table tr_community_username']: 'admin',
                                          self.report.vel['table tr_enabled']: tr_enabled})

        self.conf_settings = [self.app_name, 'Yes' if enable_snmp else 'No', 'Yes' if enable_snmp_traps else 'No','Yes' if enable_snmp_v1_v2 else 'No',enabled_v3_users,tr_host+', '+tr_version+', '+str(tr_enabled).lower()]
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.snmp_v3_table = self.report.tb(self.report.be.icon(attr=self.report.vel['icon v3_table_icon'], ignore_hidden=True).xpath)
        self.report.trap_table = self.report.tb(self.report.be.icon(attr=self.report.vel['icon trap_table_icon'], ignore_hidden=True).xpath)
        self.report.snmp_v3_table.delete()
        self.report.trap_table.delete()
        self.report.be.checkbox(ui_name=self.report.vel["checkbox enable_snmp"], ignore_hidden=True, section=self.edit_section).set(False)
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_SnmptabTabEditApply(self):
        self.gmsEditApplyTemp()
