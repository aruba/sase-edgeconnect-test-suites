import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsnmp,
    pytest.mark.test_snmp_template_snmp_save_cancel
]
class TestTemplateGroupsSNMPSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS SNMP Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_snmp']
        self.tgel = self.tg.be.el['vxoa_admin_snmp']
        
    def configDef(self):
        self.snmp_v3_tb = self.tg.tb(table=self.tg.be.icon(attr=self.tgel['icon v3_table_icon'],ignore_hidden=True).xpath)
        self.orig_data = self.snmp_v3_tb.data()
        self.tg.be.button(ui_name=self.tgel['button add'],section=self.tgel['text snmp_v3'],ignore_hidden=True).click(1)
        self.snmp_v3_tb.set(value={self.tgel['table v3_username']: genRandomChar(str_type = "alphabet",length=3)})
        self.config_def_data = self.snmp_v3_tb.data()
    
    def configUsr(self):
        self.snmp_v3_tb.delete(row=2)
        self.config_usr_data = self.snmp_v3_tb.data()
        
    def verifyCancel(self):
        curr_data = self.snmp_v3_tb.data()
        assert_true(assertRecordsEqual(curr_data, self.orig_data))
        
    def verifySaveAs(self):
        curr_data = self.snmp_v3_tb.data()
        assert_true(assertRecordsEqual(curr_data, self.config_def_data))
    
    def verifySave(self):
        curr_data = self.snmp_v3_tb.data()
        assert_true(assertRecordsEqual(curr_data, self.config_usr_data))
        
    def test_TemplateGroupsSNMPSaveCancel(self):
        self.tgSaveCancelTemp()
