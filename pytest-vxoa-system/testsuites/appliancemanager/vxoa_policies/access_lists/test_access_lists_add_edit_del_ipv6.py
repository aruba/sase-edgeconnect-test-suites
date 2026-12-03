import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.test_access_lists_add_edit_del_ipv6
]
class TestAccessListsAddEditDelIpv6(VxoaTableAddEditDelTemp,unittest.TestCase):
    """
    Verify the settings of Access Lists can be added/edited/deleted ipv6 entry.
    author: rwei
    """
    def init(self):
        self.page = Acl()
        self.entry_val_orig = [{self.page.el['table hdr_prio']: '100', 
                                self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0084') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0171') + '/64')},
                               {self.page.el['table hdr_prio']: '200',
                                self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0182') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0188') + '/64')},
                               {self.page.el['table hdr_prio']: '300',
                                self.page.el['table hdr_match_criteria']: 'Match Everything'}]
        self.entry_val_edit = [{self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0212') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0215') + '/64')},
                               {self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0216') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0217') + '/64')},
                               {self.page.el['table hdr_match_criteria']: ('Source IP/Subnet ' + lab_credentials.get('ip6_0218') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0219') + '/64')}]
    
    def before(self):
        self.step.genStep('Add an ACL')
        self.map_name = genRandomChar('alphabet', 8)
        self.page.be.button(ui_name=self.page.el['button def_add_acl']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox acl_name'], ignore_hidden=True).set(self.map_name)
        self.page.be.button(ui_name=self.page.el['button add']).click()
        self.page.be.button(ui_name=self.page.el['button def_add_entry']).click()
    
    def getRest(self):
        self.tb_rst = self.page.parseACLRest()[self.map_name]
    
    def restore(self):
        self.page.delAllACLs()
    
    def test_AccessListsAddEditDelIpv6(self):
        self.vxoaTableAddEditDelTemp()
