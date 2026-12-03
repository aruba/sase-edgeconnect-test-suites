import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsDefaultView
]
class TestAccessListsDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of Access Lists page
    author: yizhang
    """
    def init(self):
        self.page = Acl()
        self.title_section = self.page.be.icon(attr=self.page.el['icon acl_ctn']).xpath
        self.link_section = self.page.be.icon(attr=self.page.el['icon links_div']).xpath
        self.exp_btn_status = {self.page.el['button def_add_acl']:True, self.page.el['button def_del_acl']:False, 
                               self.page.el['button def_rename_acl']:False, self.page.el['button def_add_entry']:False,
                               self.page.el['button def_apply']:False}
        self.target_url = {self.page.el['link widget_route_policies']:self.drive_data['urls'][0], self.page.el['link widget_qos_policies']:self.drive_data['urls'][1],
                           self.page.el['link widget_opt_policies']:self.drive_data['urls'][2]}
    
    def before(self):
        self.page.delAllACLs()
    
    def el_is_displayed(self):
        assert_true(self.page.be.select(comment='Select Acls').is_displayed())
        assert_true(self.page.be.icon(comment='Button Cancel', attr=self.page.el['icon cancel']).is_displayed())
        assert_false(self.page.be.icon(comment='Button Cancel', attr=self.page.el['icon cancel']).is_enabled())
        
    def test_AccessListsDefaultView(self):
        self.vxoaDefaultViewTemp()
        
            
        

