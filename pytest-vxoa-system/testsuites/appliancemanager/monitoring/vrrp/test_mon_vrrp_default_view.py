import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.monitoring,
    pytest.mark.monvrrp,
    pytest.mark.test_mon_vrrp_default_view
]
class TestMonVRRPDefaultView(unittest.TestCase):
    """
    sel-796: Verify the default view of 'Monitoring - VRRP'
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = MonVRRP()
        time.sleep(5)
        
    def test_MonVRRPDefaultView(self):
        self.step.genStep("Verify the title is '%s'." % self.page.el['text sub_title'])
        assert_true(self.page.el['text sub_title'] in self.page.be.icon(attr=self.page.el['icon title_section']).text)
        
        self.step.genStep("Verify all elements are displayed.")
        for key,val in self.page.be.dict_filter(self.page.el,['link def_','text def_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val).is_displayed())
        
        common_el = self.page.be.el['common_element']
        self.step.genStep("Verify the help link(%s) and help content are displayed." % common_el['text help'])
        self.step.genInfo("Verify the help link(%s) is displayed." % common_el['text help'])
        help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        assert_true(self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=help_section).is_displayed())
        
        self.step.genInfo("Click the help link, and check the help content is displayed.")
        self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=help_section).click()
        assert_true(self.page.be.icon(attr=common_el['icon help_content'],comment='Help content', section=help_section).is_displayed())
        
        self.step.genInfo("Click the help link, and check the help content is disappeared.")
        self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=help_section).click()
        assert_false(self.page.be.icon(attr=common_el['icon help_content'],comment='Help content', section=help_section).is_displayed())
        
        self.step.genStep("Click '%s' link." % self.page.el['link def_widget_configure'])
        self.page.be.link(ui_name=self.page.el['link def_widget_configure'], section=self.page.be.icon(attr=common_el['icon links_div']).xpath).click(5)
        self.step.genStep("Verify the url of target page is correct.")
        act_url = Sel().currentURL()
        exp_url = self.drive_data['urls'][0]
        self.step.genInfo("Exp: %s, act: %s." % (exp_url, act_url))
        assert_true(exp_url in act_url)
        assert_true(Logout().logout())
        
        mode = random.choice(['router', 'server'])
        self.step.genStep("Change deployment mode to %s mode" % mode)
        spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        assert_true(setSystemMode(spsession, mode))
        spsession.close()
        assert_true(Login().login())
        self.page.menu.select()
        self.page.waitWaitingDialogInvisiable(10)
        
        self.step.genStep("Verify buttons status")
        refresh_btn = self.page.be.button(ui_name=self.page.el['button refresh'])
        assert_true(refresh_btn.is_displayed())
        assert_true(refresh_btn.is_enabled())
        
        self.step.genStep("Verify the table header is correct.")
        exp_hdr = list(self.page.be.dict_filter(self.page.el, ['table ']).values())
        act_hdr = [x for x in self.page.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            setSystemMode(spsession, 'bridge')
            spsession.close()
