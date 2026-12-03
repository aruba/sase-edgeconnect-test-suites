import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaNewMap
]
class TestSqaNewMap(unittest.TestCase):
    """
    sel-681:Verify new qosmap can be found in Map options.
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
    
    def test_SqaNewMap(self):
        self.step.genStep('Configure appliance with a new qosmap using CLI.')
        name = genRandomChar('alphabet', 8)
        createQosmap(self.spsession, name)
        
        self.step.genStep('Verify the new map is created.')
        cli_names = list(getQosmapActiveStat(self.spsession).keys())
        assert_true(name in cli_names)
        
        self.step.genStep('Open the dialog.')
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify no error is displayed.')
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_false(msg_bar.is_displayed())
        
        self.step.genStep('Verify Map options in the dialog are correct.')
        ui_names = self.page.be.select(section=self.page.tb2.select(row=1, column=self.page.el['table tb2_map'])['xpath']).options
        self.step.genInfo('CLI: %s, UI: %s.' % (cli_names, ui_names))
        assert_equal(sorted(cli_names), sorted(ui_names))
        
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
