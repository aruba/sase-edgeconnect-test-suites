import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.interfaces,
    pytest.mark.test_interfaces_default_view
]
class TestInterfacesDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of 'Configuration - Interfaces' page.
    author: rwei
    """
    def init(self):
        self.page = ConfInterfaces()
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
        self.title_section = self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.target_url = {self.page.el['link widget_monitoring']:self.drive_data['urls'][0],self.page.el['link widget_deployment']:self.drive_data['urls'][1]}
        
    def test_InterfacesDefaultView(self):
        self.vxoaDefaultViewTemp()
