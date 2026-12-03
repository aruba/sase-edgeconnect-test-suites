import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.vrrp,
    pytest.mark.test_vrrp_default_view
]
class TestVRRPDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    sel-786:Verify the default view of 'Configuration - VRRP'
    author: rwei
    """
    def init(self):
        self.page = VRRP()
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False,
                               self.page.el['button def_add']:True, self.page.el['button def_refresh']:True}
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.target_url = {self.page.el['link def_widget_monitor']: self.drive_data['urls'][0]}

    def test_vrrp_default_view(self):
        self.vxoaDefaultViewTemp()
