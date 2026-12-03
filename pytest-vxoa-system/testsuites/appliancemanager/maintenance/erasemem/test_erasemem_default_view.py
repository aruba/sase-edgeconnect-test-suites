import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.erasemem,
    pytest.mark.TestEraseMemDefaultView
]
class TestEraseMemDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the Default View is correct.
    author: tzhao
    """
    def init(self):
        self.page = EraseNetworkMem()
        self.exp_btn_status = {self.page.el['button def_erase_network_mem']:True}
    
    def verify_title(self):
        self.step.genStep("Verify the title is '%s'." % self.page.el['text title'])
        assert_true(self.page.el['text title'] in self.page.be.icon(attr=self.page.el['section title']).text)
    
    def test_EraseMemDefaultView(self):
        self.vxoaDefaultViewTemp()
