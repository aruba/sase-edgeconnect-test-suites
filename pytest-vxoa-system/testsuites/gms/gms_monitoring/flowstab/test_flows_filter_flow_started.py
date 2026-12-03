import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_filter_flow_started,
    pytest.mark.skip()
]

class TestFltFlowStarted(unittest.TestCase):
    """
    Verify the filters for 'Flow Started'
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.ft = FlowsTab()
        self.el = self.ft.be.el['gms_flows_tab']
        menu = Menu()
        menu.open(self.ft.menu_nav[0],self.ft.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(self.ft.el['text tab_name'])
        tree = DynaTree()
        appname = tree.getAppliances()
        tree.select(appname[random.randint(0,len(appname)-1)])
   
    def test_FltFlowStarted(self):
        self.step.genStep("Verify current flows table is empty")
        assert_true(self.ft.verifyCurrFlowsCount())
        self.step.genStep("Generate a flow")
        self.tgnfos = createAllTgInfos()
        sshLogin(self.tgnfos[0], self.tgnfos[1])
        assert_true(self.ft.verifyCurrFlowsCount(expected=1))
        self.step.genStep("In 5 minutes: veirfy flow is displayed when '%s' link is active" % self.el['button def_active'])
        self.ft.be.button(ui_name=self.el['button def_active']).click(1)
        assert_true(self.ft.verifyCurrFlowsCount(expected=1))
        self.step.genStep("In 5 minutes: veirfy flow is displayed when '%s' link is active" % self.el['button def_start_5min'])
        self.ft.be.button(ui_name=self.el['button def_start_5min']).click(1)
        assert_true(self.ft.verifyCurrFlowsCount(expected=1))
        self.step.genStep("Wait for 5 minutes...")
        time.sleep(300)
        self.step.genStep("After 5 minutes: veirfy flow is displayed when '%s' link is active" % self.el['button def_active'])
        self.ft.be.button(ui_name=self.el['button def_active']).click(1)
        assert_true(self.ft.verifyCurrFlowsCount(expected=1))
        self.step.genStep("After 5 minutes: veirfy flow is not displayed when '%s' link is active" % self.el['button def_start_5min'])
        self.ft.be.button(ui_name=self.el['button def_start_5min']).click(1)
        assert_true(self.ft.verifyCurrFlowsCount())
        
    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSshLogin(self.tgnfos[0])
            clearAllTgInfos(self.tgnfos)
            restoreFlowsFilters()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
