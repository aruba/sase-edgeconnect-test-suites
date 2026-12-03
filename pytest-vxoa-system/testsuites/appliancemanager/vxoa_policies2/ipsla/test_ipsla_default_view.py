import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.ipsla,
    pytest.mark.test_ipsla_default_view
]
class TestIpslaDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    VXOA-28113: Verify default view of page "IP SLA" is correct.
    author: yizhang
    """
    def init(self):
        self.page = ConfIpsla()
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.exp_btn_status = {self.page.el['button def_add']:True, self.page.el['button refresh']:True, self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
        
    def test_ipsla_default_view(self):
        self.vxoaDefaultViewTemp()
