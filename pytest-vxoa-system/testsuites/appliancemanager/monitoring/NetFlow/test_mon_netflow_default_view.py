import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.netflow,
    pytest.mark.TestMonNetflowDefaultView
]
class TestMonNetflowDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-785:Verify the default view of "Netflow" page.
    author: zzhou
    """
    def init(self):
        self.page = MonNetflow()
        self.exp_btn_status = {self.page.el['button def_table']: True,
                               self.page.el['button def_chart']: True,
                               self.page.el['button def_refresh']: True}
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.help_section = self.title_section
        self.target_url = {self.page.el['link widget_conf']:self.drive_data['config_title'][0]} 

    def before(self):
        self.step.genStep("Verify '%s' view is selected." % self.page.el['button def_table'])
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_table']).loc.get_attribute('class'))

    def test_monNetflowDefaultView(self):
        self.vxoaDefaultViewTemp()
