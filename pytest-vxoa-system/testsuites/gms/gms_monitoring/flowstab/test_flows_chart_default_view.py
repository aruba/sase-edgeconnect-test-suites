import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_chart_default_view
]

class TestFlowChartsDefaultView(unittest.TestCase):
    """
    Verify the default view of flow charts in Flows tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        tree = DynaTree()
        app = tree.getAppliances()[0]
        self.step.genStep("Select appliance %s in the tree" % app)
        tree.select(app)
        
    def test_FlowChartsDefaultView(self):
        flows = FlowsTab()
        menu = Menu()
        menu.open(flows.menu_nav[0],flows.menu_nav[1])
        self.step.genStep("Generate a flow.")
        self.tgs_info = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], ["21"])
        self.step.genStep('Customize the table header and to make header of "Chart" is displayed.')
        flows.be.button(ui_name=flows.el['button customize']).click(1)
        flows.be.checkbox(ui_name=flows.el['checkbox customize_chart'], section=flows.el['section custom_table']).set(True)
        flows.be.button(ui_name=flows.el['button ok'], section=flows.el['section custom_table']).click(1)
        self.step.genStep("Click Flow chart Link in flows table")
        flows.tb.select(row=1, column=flows.el['checkbox customize_chart'], click=1)
        self.step.genStep("Verify flow charts dialog title")
        assert_true(flows.be.text(ui_name=flows.el["text title_flow_chart"]).is_displayed())
        for val in list(flows.be.dict_filter(flows.el, ["chart_"]).values()):
            self.step.genStep("Verify '%s' in flow charts dialog" % val)
            assert_true(flows.be.text(ui_name=val, section=flows.el["text title_flow_chart"]).is_displayed())
        flows.be.button(ui_name=flows.el["button chart_close"], section=flows.el["text title_flow_chart"]).click()
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs_info[0], self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
