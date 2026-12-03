import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgauth,
    pytest.mark.test_template_groups_auth_save_cancel
]
class TestTemplateGroupsAuthSaveCancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS Auth/RADIUS/TACACS+ Template
    author: rwei
    """
    def init(self):
        self.temp = self.tg.el['link tn_auth_radius_tacacs']
        self.tgel = self.tg.be.el['gms_template_auth']
        
    def configDef(self):
        self.radius_tb = self.tg.tb(table=self.tgel['text radius_server_title'])
        self.tacacs_tb = self.tg.tb(table=self.tgel['text tacacs_server_title'])
        self.orig_data1 = self.radius_tb.data(columns=[self.tgel['text radius_server_table_header_key'],''], included=False)
        self.orig_data2 = self.tacacs_tb.data(columns=[self.tgel['text tacacs_server_table_header_key'],''], included=False)
        self.tg.be.button(ui_name=self.tgel['button radius_server_add'], section=self.tgel['text radius_server_title']).click(1)
        self.radius_tb.set(value={self.tgel['text radius_server_table_header_server']: genIpAddr()[0], self.tgel['text radius_server_table_header_key']: genRandomChar("alphabet", 8)})
        self.tg.be.button(ui_name=self.tgel['button tacacs_server_add'], section=self.tgel['text tacacs_server_title']).click(1)
        self.tacacs_tb.set(value={self.tgel['text tacacs_server_table_header_server']: genIpAddr()[0], self.tgel['text tacacs_server_table_header_key']: genRandomChar("alphabet", 8)})
        self.config_def_data1 = self.radius_tb.data(columns=[self.tgel['text radius_server_table_header_key'],''], included=False)
        self.config_def_data2 = self.tacacs_tb.data(columns=[self.tgel['text tacacs_server_table_header_key'],''], included=False)
    
    def configUsr(self):
        self.radius_tb.delete()
        self.tacacs_tb.delete()
        self.config_usr_data1 = self.radius_tb.data(columns=[self.tgel['text radius_server_table_header_key'],''], included=False)
        self.config_usr_data2 = self.tacacs_tb.data(columns=[self.tgel['text tacacs_server_table_header_key'],''], included=False)
        
    def verifyCancel(self):
        curr_data1 = self.radius_tb.data(columns=[self.tgel['text radius_server_table_header_key'],''], included=False)
        curr_data2 = self.tacacs_tb.data(columns=[self.tgel['text tacacs_server_table_header_key'],''], included=False)
        assert_true(assertRecordsEqual(curr_data1, self.orig_data1))
        assert_true(assertRecordsEqual(curr_data2, self.orig_data2))
        
    def verifySaveAs(self):
        curr_data1 = self.radius_tb.data(columns=[self.tgel['text radius_server_table_header_key'],''], included=False)
        curr_data2 = self.tacacs_tb.data(columns=[self.tgel['text tacacs_server_table_header_key'],''], included=False)
        assert_true(assertRecordsEqual(curr_data1, self.config_def_data1))
        assert_true(assertRecordsEqual(curr_data2, self.config_def_data2))
        
    def verifySave(self):
        curr_data1 = self.radius_tb.data(columns=[self.tgel['text radius_server_table_header_key'],''], included=False)
        curr_data2 = self.tacacs_tb.data(columns=[self.tgel['text tacacs_server_table_header_key'],''], included=False)
        assert_true(assertRecordsEqual(curr_data1, self.config_usr_data1))
        assert_true(assertRecordsEqual(curr_data2, self.config_usr_data2))
        
    def test_TemplateGroupsAuthSaveCancel(self):
        self.tgSaveCancelTemp()
