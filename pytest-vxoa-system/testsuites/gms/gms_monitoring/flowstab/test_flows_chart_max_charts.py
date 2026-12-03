import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_chart_max_charts
]

class TestFlowsChartMaxCharts(unittest.TestCase):
    """
    Verify max 20 charts can be displayed in Flows tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        tree = DynaTree()
        app = tree.getAppliances()[0]
        self.step.genStep("Select appliance %s in the tree" % app)
        tree.select(app)
        
    def test_FlowChartsMaxCharts(self):
        flows = FlowsTab()
        menu = Menu()
        menu.open(flows.menu_nav[0],flows.menu_nav[1])
        self.step.genStep("Generate 21 flows.")
        ports = [str(x) for x in range(10000,10021)]
        self.tgs_info = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], ports)
        time.sleep(1)
        assert_true(flows.verifyCurrFlowsCount(expected=21))
        flow_table = []
        search_box = flows.be.inputbox(ui_name=flows.el['inputbox search'], section=flows.be.icon(attr=flows.el['icon flows_grid']).xpath)
        self.step.genStep('Customize the table header and to make header of "Chart" is displayed.')
        flows.be.button(ui_name=flows.el['button customize']).click(1)
        flows.be.checkbox(ui_name=flows.el['checkbox customize_chart'], section=flows.el['section custom_table']).set(True)
        flows.be.button(ui_name=flows.el['button ok'], section=flows.el['section custom_table']).click(1)
        self.step.genStep("Click the first Flow chart Link in flows table")
        search_box.set(10000)
        time.sleep(0.5)
        flow_table.append(flows.data(columns=[flows.el['table ip1'],flows.el['table port1'],flows.el['table ip2'],flows.el['table port2']])[0])
        flows.tb.select(row=1, column=flows.el['checkbox customize_chart'], click=1)
        self.step.genStep("Resize the flow charts dialog to avoid covering the links")
        diagonal_se = flows.be.icon(attr=flows.el['icon resize_chart'], ignore_hidden=True).loc
        flows.be.action_chains.drag_and_drop_by_offset(diagonal_se, -10, 0).perform()
        self.step.genStep("Click 19 Flow chart Links in flows table")
        for n in range(10001, 10020):
            search_box.set(n)
            time.sleep(1.5)
            flow_table.append(flows.data(columns=[flows.el['table ip1'],flows.el['table port1'],flows.el['table ip2'],flows.el['table port2']])[0])
            time.sleep(1)
            flows.tb.select(row=1, column=flows.el['checkbox customize_chart'], click=0.5)
        self.step.genStep("Verify 20 flow charts are displayed")
        time.sleep(5)
        charts = flows.flowCharts()
        assert_equal(len(charts), 20)
        self.step.genStep("Click last flow chart Link in flows table")
        search_box.set(10020)
        time.sleep(0.5)
        flow_table.append(flows.data(columns=[flows.el['table ip1'],flows.el['table port1'],flows.el['table ip2'],flows.el['table port2']])[0])
        flows.tb.select(row=1, column=flows.el['checkbox customize_chart'], click=5.5)
        self.step.genStep("Verify only 20 flow charts are displayed")
        charts = flows.flowCharts()
        assert_equal(len(charts), 20)
        self.step.genStep("Verify IP1/Port1 and IP2/Port2 are the first 20 flows")
        for n in range(0, 20):
            table_ip1port1 = "%s/%s" % (flow_table[n][0], flow_table[n][1])
            table_ip2port2 = "%s/%s" % (flow_table[n][2], flow_table[n][3])
            chart_ip1port1 = flows.be.icon(ui_name=flows.el["text chart_ip_port_1"],attr="val",section=charts[n]).text
            chart_ip2port2 = flows.be.icon(ui_name=flows.el["text chart_ip_port_2"],attr="val",section=charts[n]).text
            self.step.genInfo("Chart %s. IP1/Port1: Table: %s Chart: %s" % (n+1, table_ip1port1, chart_ip1port1))
            assert_equal(table_ip1port1, chart_ip1port1)
            self.step.genInfo("Chart %s. IP2/Port2: Table: %s Chart: %s" % (n+1, table_ip2port2, chart_ip2port2))
            assert_equal(table_ip2port2, chart_ip2port2)
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs_info[0], self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
