import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaNo2MapsInCommon
]
class TestSqaNo2MapsInCommon(unittest.TestCase):
    """
    sel-679:Verify error will be displayed when opening dialog for the appliances not having 2 maps in common.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ScheduleQA()
        self.tree = DynaTree()
        self.tree.select(self.tree.el['link tree_root'])
        self.menu = Menu()
        self.spsessions = [ApplianceSession(x) for x in GmsTestGlobals.getTestbed().SPs()]
    
    def test_SqaNo2MapsInCommon(self):
        self.step.genStep('Delete all maps execept for map1 using CLI for both appliances.')
        list(map(lambda x: restoreQosmap(x), self.spsessions))
        
        self.step.genStep('Open the dialog.')
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify error "%s" is displayed.' % self.page.el['text error_at_least_2_maps'])
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.el['text error_at_least_2_maps'])
        
        self.step.genStep('Close the dialog.')
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(2)
        
        name = genRandomChar('alphabet', 8)
        self.step.genStep('Configure appliances with the same name "%s" using CLI.' % name)
        list(map(lambda x: createQosmap(x, name), self.spsessions))
        list(map(lambda x: assert_true(name in list(getQosmapActiveStat(x).keys())), self.spsessions))
        
        self.step.genStep('Re-open the dialog.')
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify no error is displayed.')
        assert_false(msg_bar.is_displayed())
        
        self.step.genStep('Close the dialog.')
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(2)
        
    def tearDown(self):
        try:
            list(map(lambda x: restoreQosmap(x), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
