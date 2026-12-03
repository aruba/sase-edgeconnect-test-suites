import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.interfaces,
    pytest.mark.test_mon_interfaces_valid_chart
]
class TestMonInterfacesValidChart(unittest.TestCase):
    """
    sel-636:Validation in "Chart" view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = MonInterfaces()
    
    def test_monInterfacesValidChart(self):
        self.page.be.button(ui_name=self.page.el['button def_chart']).click()
        self.step.genStep("Verify system can draw a correct chart")
        self.step.genInfo("Choose the chart parameters")
        inf = random.choice(self.page.be.select(ui_name=self.page.el['select inf']).options)
        met = random.choice(self.page.be.select(ui_name=self.page.el['select metric']).options)
        self.page.be.select(ui_name=self.page.el['select inf']).set(inf)
        self.page.be.select(ui_name=self.page.el['select metric']).set(met)
        self.step.genInfo("A chart is displayed")
        self.page.be.button(ui_name=self.page.el['button plot']).click(3)
        assert_true(self.page.be.icon(attr=self.page.el['icon chart_cont']).is_displayed())
        self.step.genStep("Verify the indication of chart matches the parameters")
        self.step.genStep("Verify the 'close' function")       
        self.page.be.icon(attr=self.page.el['icon chart_x']).click()
        assert_false(self.page.be.icon(attr=self.page.el['icon chart_cont']).is_existed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
