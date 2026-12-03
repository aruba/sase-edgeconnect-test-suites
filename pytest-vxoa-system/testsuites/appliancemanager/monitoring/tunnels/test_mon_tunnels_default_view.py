import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.mon_tunnels,
    pytest.mark.test_mon_tunnels_defview
]
class TestMonTunnelsDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-648:Verify the default view
    author: tjiaen
    """
    def init(self):
        self.page = MonTunnels()
        self.exp_btn_status = {self.page.el['button def_1hr']: True,
                                self.page.el['button def_12hr']: True,
                                self.page.el['button def_24hr']: True,
                                self.page.el['button def_7d']: True,
                                self.page.el['button def_30d']: True,
                                self.page.el['button def_download']: True,
                                self.page.el['button def_refresh']: True}
        self.title_section = self.page.be.icon(attr=self.page.el['section title'])
        self.help_section = self.title_section
        self.link_section = self.page.be.icon(attr=self.page.el['section config']).xpath
        self.target_url = {self.page.el['link widget_config']:self.drive_data['config_title'][0]}
        
    def el_is_displayed(self):
        self.step.genStep("Verify '%s' view is selected." % self.page.el['button def_1hr'])
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_1hr']).loc.get_attribute('class'))
        self.step.genInfo("Verify the Inputbox 'Search' is displayed")
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search']).is_displayed()
    
    def test_monTunnelsDefaultView(self):
        self.vxoaDefaultViewTemp()
