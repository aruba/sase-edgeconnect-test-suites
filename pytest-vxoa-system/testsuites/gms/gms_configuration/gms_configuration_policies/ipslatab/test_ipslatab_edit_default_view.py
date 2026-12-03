import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.ipslatab,
    pytest.mark.test_ipslatab_edit_default_view
]
class TestIpslatabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Edit dialog in IP SLA Tab.
    author: yizhang
    """
    def init(self):
        self.report = IpslaTab()
        self.report.vel = self.report.be.el['vxoa_conf_ipsla']
        self.exp_btn_status = {self.report.vel['button def_add']:True}
        
    def test_IpslatabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
