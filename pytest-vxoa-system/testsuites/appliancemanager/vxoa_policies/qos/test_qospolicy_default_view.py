import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQosPolicyDefaultView
]
class TestQosPolicyDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of "QoS Policy" page is right.
    author: yizhang
    """
    def init(self):
        self.page = QoS()
        self.title_section = self.page.be.icon(attr=self.page.el['icon el_section']).xpath
        self.exp_btn_status = {self.page.el['button def_add_map']:True, self.page.el['button def_del_map']:False, self.page.el['button def_rename_map']:True, self.page.el['button def_add_entry']:True, self.page.el['button def_apply']:False}
        self.target_url = {self.page.el['link widget_route']:self.drive_data['urls'][0], self.page.el['link widget_opt']:self.drive_data['urls'][1], self.page.el['link widget_acl']:self.drive_data['urls'][2], self.page.el['link widget_shaper']:self.drive_data['urls'][3]}
    
    def el_is_displayed(self):
        self.step.genInfo('Verify Cancel button is displayed and disabled.')
        cancel_btn = self.page.be.icon(attr=self.page.el['icon cancel'])
        assert_true(cancel_btn.is_displayed())
        assert_false(cancel_btn.is_enabled())
    
    def test_qosPolicyDefaultView(self):
        self.vxoaDefaultViewTemp()
        
