import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.test_snmptab_edit_cancel
]
class TestSnmptabTabEditCancel(GmsEditCancelTemp, unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in snmp tab works well.
    author: yizhang
    """

    def init(self):
        self.report = SNMPTab()
        self.report.vel = self.report.be.el['vxoa_admin_snmp']

    def extra(self):
        self.report.be.checkbox(ui_name=self.report.vel["checkbox enable_snmp"], ignore_hidden=True, section=self.edit_section).set(True)
        time.sleep(2)
        
        self.enable_snmp_traps = self.report.be.checkbox(ui_name=self.report.vel['checkbox enable_snmp_traps'], ignore_hidden=True, section=self.edit_section)
        self.default_trap_community = self.report.be.inputbox(ui_name=self.report.vel['inputbox default_trap_community'], ignore_hidden=True, section=self.edit_section)

        self.enable_snmp_v1_v2 = self.report.be.checkbox(ui_name=self.report.vel['checkbox enable_snmp_v1_v2'], ignore_hidden=True, section=self.edit_section)

        self.report.snmp_v3_table = self.report.tb(self.report.be.icon(attr=self.report.vel['icon v3_table_icon'], ignore_hidden=True).xpath)
        self.report.trap_table = self.report.tb(self.report.be.icon(attr=self.report.vel['icon trap_table_icon'], ignore_hidden=True).xpath)
        
    def verifyApplyCancelButtons(self, enabled=True):
        button_set = self.report.be.icon(attr=self.common_el['icon btn_set'], section=self.edit_section).xpath
        self.apply_btn = self.report.be.button(ui_name=self.common_el['button apply'], section=button_set)
        self.cancel_btn = self.report.be.button(ui_name=self.common_el['button cancel'], section=button_set)
        self.report.be.checkbox(ui_name=self.report.vel["checkbox enable_snmp"], ignore_hidden=True, section=self.edit_section).set(True)
        time.sleep(2)
        
    def config(self):
        self.enable_snmp_traps.set(False)
        self.default_trap_community.set(genRandomChar(None, 6))

        self.enable_snmp_v1_v2.set(False)

        self.report.be.button(ui_name=self.report.vel['button add'], section=self.report.be.icon(attr=self.report.vel['icon v3_add']).xpath).click()
        self.report.snmp_v3_table.set(value={self.report.vel['table v3_enabled']: False,
                                             self.report.vel['table v3_username']: 'admin',
                                             self.report.vel['table v3_auth_type']: '',
                                             self.report.vel['table v3_auth_password']: genRandomChar('alphabet', 10),
                                             self.report.vel['table v3_pri_type']: '',
                                             self.report.vel['table v3_pri_password']: genRandomChar('alphabet', 10)})

        self.report.be.button(ui_name=self.report.vel['button add'], section=self.report.be.icon(attr=self.report.vel['icon addcontain']).xpath).click()
        self.report.trap_table.set(value={self.report.vel['table tr_host']: (lab_credentials.get('ip_3022')),
                                          self.report.vel['table tr_version']: '',
                                          self.report.vel['table tr_community_username']: 'admin',
                                          self.report.vel['table tr_enabled']: False})

    def getSettings(self):
        settings = []

        settings.append(self.enable_snmp_traps.value)
        settings.append(self.default_trap_community.value)

        settings.append(self.enable_snmp_v1_v2.value)

        settings.append(self.report.snmp_v3_table.data())
        settings.append(self.report.trap_table.data())

        return settings

    def test_SnmptabTabEditCancel(self):
        self.gmsEditCancelTemp()
