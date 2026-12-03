import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.restartsys,
    pytest.mark.TestRestartSysDefaultView
]
class TestRestartSysDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of Restart System page is correct
    author: yizhang
    """
    def init(self):
        self.page = Restart()
        self.exp_btn_status = {self.page.el['button def_reboot']:True, self.page.el['button def_reboot_clean']:True, self.page.el['button def_shutdown']:True}
        self.title_section = self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        
    def el_is_displayed(self):
        for i in range(1,4):
            self.step.genInfo('Description "%s" is displayed.' % self.page.el['text desc%s' % i])
            assert_equal(self.page.be.icon(attr=self.page.el['icon desc'], num=i).text.split('\n')[1].strip(), self.page.el['text desc%s' % i])
        
    def test_RestartSysDefaultView(self):
        self.vxoaDefaultViewTemp()
        
