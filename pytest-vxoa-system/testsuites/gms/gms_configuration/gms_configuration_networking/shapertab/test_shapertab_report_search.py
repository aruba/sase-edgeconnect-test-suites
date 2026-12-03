import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_search
]
class TestShaperTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctlty in outbound page
    author: wchen
    """
    def init(self):
        self.report = ShaperTab()
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.init()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        tree = DynaTree()
        tree.select(self.report.be.el['gms_tree']['link tree_root'])
        self.report.waitProgressBarInvisiable()
        self.search_column = self.report.el['table min_bandwidth']
        self.search_area = None

    def before(self):
        self.step.genStep("click outbound first")
        self.report.be.button(ui_name=self.report.el['button outbound']).click(1)
        self.report.tb = self.report.tb(index=self.report.el['table traffic_id'],table=self.report.be.icon(attr=self.report.el['icon position'], ignore_hidden=True).xpath)

    def test_shaperTabSearch(self):
        self.reportSearchTemp()
