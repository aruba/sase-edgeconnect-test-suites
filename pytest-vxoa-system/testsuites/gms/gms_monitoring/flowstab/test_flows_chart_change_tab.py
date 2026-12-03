import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_chart_change_tab
]

class TestFlowChartsChangeTab(unittest.TestCase):
    """
    Verify the flow charts are displayed when navigate to other tabs
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        tree = DynaTree()
        app = tree.getAppliances()[0]
        self.step.genStep("Select appliance %s in the tree" % app)
        tree.select(app)
        
    def test_FlowChartsChangeTab(self):
        flows = FlowsTab()
        tabnav = TabNav()
        menu = Menu()
        menu.open(flows.menu_nav[0],flows.menu_nav[1])
        self.step.genStep("Generate a flow.")
        self.tgs_info = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], ["21"])
        time.sleep(1)
        self.step.genStep("Generate a flow.")
        self.step.genStep('Customize the table header and to make header of "Chart" is displayed.')
        flows.be.button(ui_name=flows.el['button customize']).click(1)
        flows.be.checkbox(ui_name=flows.el['checkbox customize_chart'], section=flows.el['section custom_table']).set(True)
        flows.be.button(ui_name=flows.el['button ok'], section=flows.el['section custom_table']).click(1)
        self.step.genStep("Click Flow chart Link in flows table")
        assert_true(flows.verifyCurrFlowsCount(expected=1))
        flows.tb.select(row=1, column=flows.el['checkbox customize_chart'], click=1)
        self.step.genStep("Verify flow charts dialog title")
        assert_true(flows.be.text(ui_name=flows.el["text title_flow_chart"]).is_displayed())
        self.step.genStep("Navigate to other tab and Verify flow charts dialog")
        tabnav.switch(menu.be.el['gms_main_menu']['link tabs_dashboard'])
        assert_equal(tabnav.activeTab(), menu.be.el['gms_main_menu']['link tabs_dashboard'])
        assert_true(flows.be.text(ui_name=flows.el["text title_flow_chart"]).is_displayed())
        self.step.genStep("Navigate back to flows tab and Verify flow charts dialog")
        tabnav.switch(flows.el['text tab_name'])
        assert_equal(tabnav.activeTab(), flows.el['text tab_name'])
        assert_true(flows.be.text(ui_name=flows.el["text title_flow_chart"]).is_displayed())
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs_info[0], self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
