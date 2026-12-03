import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.debug,
    pytest.mark.test_debug_default_view,
    pytest.mark.sanity_test
]
class TestDebugTabDefaultView(unittest.TestCase):
    """
    Verify the default view of debug tab
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = DebugTab()

    def test_debugTabDefaultView(self):
        self.step.genStep('Open the page of debug directly.')
        gms_menu = Menu()
        gms_menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        time.sleep(5)
        
        self.step.genStep('Verify the title is displayed .')
        self.page.be.text(ui_name=self.page.el['text title']).is_displayed()
        
        for key,val in list(self.page.be.dict_filter(self.page.el,'link ').items()):
            self.step.genStep('Click the tab of %s, Verify all of these elements in this page has been display' %val )
            self.page.be.link(ui_name=val).click(3)
            time.sleep(20)
            if val == self.page.el['link stack_dump']:
                self.page.be.text(ui_name=self.page.el['text sd_thread_id']).is_displayed() 
                self.page.be.text(ui_name=self.page.el['text sd_stack_trace']).is_displayed()
            else:
                first_list = [i[0] for i in val.split(' ')]
                first_name = 'table'+' '+first_list[0].lower()+first_list[1].lower()+'_' if len(first_list)==2 else 'table'+' '+first_list[0].lower()+'_'
                exp_hdr = list(self.page.be.dict_filter(self.page.el, [first_name]).values())    
                new_tb = self.page.tb(table=self.page.be.icon(attr=self.page.el['icon table_dialog'],ignore_hidden=True))            
                act_hdr = [x for x in new_tb.header if x]
                self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
                assert_equal(sorted(exp_hdr),sorted(act_hdr))

            self.page.be.text(ui_name=self.page.el['inputbox search']).is_displayed()
        
        self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text title']).click()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
