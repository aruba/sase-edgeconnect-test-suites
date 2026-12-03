import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.test_snmptab_edit_default_view
]
class TestSNMPTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "SNMP"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = SNMPTab()
        self.report.vel = self.report.be.el['vxoa_admin_snmp']
    
    def extra(self):
        self.report.be.checkbox(ui_name=self.report.vel["checkbox enable_snmp"], ignore_hidden=True, section=self.edit_section).set(True)
        time.sleep(2)
    
    def verifyApplyCancelButtons(self):
        button_set = self.report.be.icon(attr=self.common_el['icon btn_set'], section=self.edit_section).xpath
        self.step.genInfo("Verify '%s' is displayed." % self.common_el['button apply'])
        assert_true(self.report.be.button(ui_name=self.common_el['button apply'], section=button_set).is_displayed())
        self.step.genInfo("Verify '%s' is displayed." % self.common_el['button cancel'])
        assert_true(self.report.be.button(ui_name=self.common_el['button cancel'], section=button_set).is_displayed())
    
    def verifyTable(self):
        self.step.genStep("Verify table header of '%s' is correct." % self.report.vel['text snmp_v3'])
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, 'table v3').values())
        self.report.vtb = self.report.tb(table=self.edit_section)
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
        
        self.step.genStep("Verify table header of '%s' is correct." % self.report.vel['text trap_receivers'])
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, 'table tr').values())
        self.report.vtb = self.report.tb(table=self.report.be.icon(attr=self.report.vel['icon trap_table']).xpath)
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
        
    def after(self):
        self.step.genStep("Verify below elements are displayed.")
        for value in list(self.report.be.dict_filter(self.report.vel, ['icon snmp_check', 'icon snmp_trap_check', 'icon default_trap_comm', 'icon snmp_v1v2_check', 'icon readonly_comm']).values()):
            assert_true(self.report.be.icon(attr=value).is_displayed())
            
        self.step.genStep("Verify button Add in SNMP V1/V2 section is displayed and enabled.")
        add1 = self.report.be.button(ui_name=self.report.vel['button add'], section=self.report.be.icon(attr=self.report.vel['icon v3_add']).xpath)
        assert_true(add1.is_displayed() and add1.is_enabled())
        
        self.step.genStep("Verify button Add in Trap Receivers section is displayed and enabled.")
        add2 = self.report.be.button(ui_name=self.report.vel['button add'], section=self.report.be.icon(attr=self.report.vel['icon addcontain']).xpath)
        assert_true(add2.is_displayed() and add2.is_enabled())
    
    def test_SNMPTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
