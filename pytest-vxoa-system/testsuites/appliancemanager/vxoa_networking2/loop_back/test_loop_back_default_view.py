import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.loop_back,
    pytest.mark.test_loop_back_default_view
]
class TestLoopBackDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    VXOA-49399: [VXOA-Configuration-Loopback] Verify the default view of the Loopback page are displayed properly
    author: jlin
    """

    def init(self):
        self.page = ConfLoopback()
        self.exp_btn_status = {self.page.el['button def_apply']: False, self.page.el['button def_cancel']: False}
        # self.title_section = self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.target_url = {self.page.el['link widget_interfaces']: self.drive_data['urls'][0],
                           self.page.el['link widget_deployment']: self.drive_data['urls'][1]}
        self.verify_button_link_text_status_needed = False

    def test_loop_back_default_view(self):
        self.vxoaDefaultViewTemp()
