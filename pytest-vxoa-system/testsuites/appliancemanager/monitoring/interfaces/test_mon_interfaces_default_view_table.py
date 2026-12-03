import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.interfaces,
    pytest.mark.test_mon_interfaces_defview_table
]
class TestMonInterfacesDefaultViewTable(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-624:Verify default view of Monitoring - Interfaces when "Table" is pressed
    author: tjiaen
    """
    def init(self):
        self.page = MonInterfaces()
        self.exp_btn_status = {self.page.el['button def_table']: True,
                                self.page.el['button def_chart']: True,
                                self.page.el['button def_refresh']: True}
                                
        self.title_section = self.page.be.icon(attr=self.page.el['section title'])
        self.help_section = self.title_section
        self.link_section = self.page.be.icon(attr=self.page.el['section config']).xpath
        self.target_url = {self.page.el['link widget_config']:self.drive_data['config_title'][0]}
    
    def get_table_header(self):
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table def_']).values())]
        self.act_hdrs = [[x for x in self.page.tb.header if x]]
    
    def el_is_displayed(self):
        self.step.genStep("Verify '%s' view is selected." % self.page.el['button def_table'])
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_table']).loc.get_attribute('class'))
        self.step.genInfo("Verify the title is displayed")
        title = self.page.be.icon(attr=self.page.el['section title']).text
        assert_true(title.find("Interfaces") == 0)
        self.step.genInfo("Verify the radiobuttons are displayed")
        assert_true(self.page.be.radiobutton(ui_name=self.page.el['radiobutton bytes'], axes='preceding-sibling').is_displayed())
        assert_true(self.page.be.radiobutton(ui_name=self.page.el['radiobutton mbytes'], axes='preceding-sibling').is_displayed())
        self.step.genInfo("Verify '{}' is selected by default.".format(self.page.el['radiobutton bytes']))
        assert_equal(self.page.be.radiobutton(ui_name=self.page.el['radiobutton bytes'], axes='preceding-sibling').value, True)
    
    def test_monInterfacesDefaultViewTable(self):
        self.vxoaDefaultViewTemp()
