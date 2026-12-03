import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.interfaces,
    pytest.mark.test_mon_interfaces_defview_chart
]
class TestMonInterfacesDefaultViewChart(unittest.TestCase):
    """
    sel-626:Verify default view of Monitoring - Interfaces when "Chart" is pressed
    author: tjiaen
    """     
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = MonInterfaces()
        self.exp_btn_status = {'button def_table': True,
                               'button def_chart': True,
                               'button plot': True}
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
               
    def test_monInterfacesDefaultViewChart(self):
        self.page.be.button(ui_name=self.page.el['button def_chart']).click()
        self.step.genStep("Verify '%s' view is selected." % self.page.el['button def_chart'])
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_chart']).loc.get_attribute('class'))
        
        #Verify the help(?) link
        common_el = self.page.be.el['common_element']
        title_section = self.page.be.icon(attr=self.page.el['section title'])
        self.step.genStep("Verify the help link(%s) and help content are displayed." % common_el['text help'])
        self.step.genInfo("Verify the help link(%s) is displayed." % common_el['text help'])
        assert_true(self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=title_section).is_displayed())
        self.step.genInfo("Click the help link, and check the help content is displayed.")
        self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=title_section).click()
        assert_true(self.page.be.icon(attr=common_el['icon help_content'],comment='Help content', section=title_section).is_displayed())
        self.step.genInfo("Click the help link, and check the help content is disappeared.")
        self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=title_section).click()
        assert_false(self.page.be.icon(attr=common_el['icon help_content'],comment='Help content', section=title_section).is_displayed())
        for key in self.exp_btn_status:
            self.step.genInfo("Verify '{0}' is {1}.".format(key,"enabled" if self.exp_btn_status[key] else "disabled"))
            assert_true(self.page.be.button(ui_name=self.page.el[key]).is_enabled() == self.exp_btn_status[key])
                
        self.step.genInfo("Verify link 'Configuration' is displayed.")
        assert_true(self.page.be.link(ui_name=self.page.el['link widget_config'], section=self.page.be.icon(attr=self.page.el['section config']).xpath).is_displayed())
        self.step.genInfo("Verify 'Text Filter' is displayed.")
        assert_true(self.page.be.text(ui_name=self.page.el['text filter']).is_displayed())
        self.step.genInfo("Verify 'Text Metric to plot' is displayed.")
        assert_true(self.page.be.text(ui_name=self.page.el['text mtp']).is_displayed())
        self.step.genInfo("Verify 'Select Interface' is displayed.")
        assert_true(self.page.be.select(ui_name=self.page.el['select inf']).is_displayed())
        self.step.genInfo("Verify 'Select Metric' is displayed.")
        assert_true(self.page.be.select(ui_name=self.page.el['select metric']).is_displayed())
        
        self.step.genStep("Verify the link is correct")
        self.page.be.link(ui_name=self.page.el['link widget_config'], section=self.page.be.icon(attr=self.page.el['section config']).xpath).click(10)
        assert_true(self.drive_data['config_title'][0] in Sel().driver.current_url.lower()) 
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
