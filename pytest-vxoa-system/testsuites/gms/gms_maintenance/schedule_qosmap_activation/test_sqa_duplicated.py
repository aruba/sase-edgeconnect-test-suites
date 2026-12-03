import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaDuplicated,
    pytest.mark.sanity_test
]
class TestSqaDuplicated(unittest.TestCase):
    """
    sel-680:Verify duplicate qosmap activation records can't be scheduled.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ScheduleQA()
        app = ApMgmGlobals.getAppliance()
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))
        self.menu = Menu()
        self.spsession = ApplianceSession(app)
    
    def test_SqaDuplicated(self):
        self.step.genStep('Configure appliance with a new qosmap using CLI.')
        createQosmap(self.spsession, genRandomChar('alphabet', 8))
        
        self.step.genStep('Open the dialog.')
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify no error is displayed.')
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_false(msg_bar.is_displayed())
        
        self.step.genStep('Configure entries with same Map, Schedule.')
        self.page.tb2.set(row=1, value={self.page.el['table tb2_map']:'map1'})
        sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
        self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(1)
        self.page.be.button(ui_name=self.page.el['button ok']).click(1)
        
        self.page.tb2.set(row=1, value={self.page.el['table tb2_map']:'map1'})
        sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
        self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(1)
        self.page.be.button(ui_name=self.page.el['button ok']).click(1)
        
        self.step.genStep('Verify error "%s" is displayed.' % self.page.el['text error_duplicated'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.el['text error_duplicated'])
        
        self.step.genStep('Verify buttons "%s" and "%s" are disabled.' % (self.page.el['button def_add'], self.page.el['button def_schedule_qosmap']))
        assert_false(self.page.be.button(ui_name=self.page.el['button def_add']).is_enabled())
        assert_false(self.page.be.button(ui_name=self.page.el['button def_schedule_qosmap']).is_enabled())
        
        self.step.genStep('Close the dialog.')
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(2)
        
    def tearDown(self):
        try:
            restoreQosmap(self.spsession)
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
