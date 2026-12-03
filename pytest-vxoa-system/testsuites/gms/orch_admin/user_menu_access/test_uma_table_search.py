import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.user_menu_access,
    pytest.mark.test_UmaTableSearch
]
class TestUmaTableSearch(ReportSearchTemp, unittest.TestCase):
    """
    Verify the function of "Search" field works well in dialog of user menu access.
    author: bdong
    """
    
    def init(self):
        self.report = Uma()
        self.search_column = self.report.el['table un']
        
    def before(self):
        self.step.genStep('Add two records to dialog table.')
        self.search_area = self.report.be.icon(attr=self.report.el['icon main_dialog'], attr_partial=False).xpath
        self.report.be.button(ui_name=self.report.el['button def_add'], section=self.search_area).click(1)
        bdc_sec = self.report.be.icon(attr=self.report.el['icon body_dlg_cal'], attr_partial=False).xpath
        name1 = genRandomChar('alphabet',6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox name'], section=bdc_sec).set(name1)
        self.report.be.button(ui_name=self.report.el['button cal_ok'], section=bdc_sec).click(1.6)
        btn_add_usr = self.report.be.button(ui_name=self.report.el['button def_add_user'], section=self.search_area)
        btn_add_usr.click(0.5)
        rcd_a = genRandomChar('alphabet',6)
        self.report.tb.set(value={self.report.el['table un']:rcd_a})
        btn_add_usr.click(0.5)
        rcd_b = genRandomChar('alphabet',6)
        self.report.tb.set(value={self.report.el['table un']:rcd_b})
        
    def after(self):
        self.step.genStep('Delete all menu accesses.')
        self.report.be.button(ui_name=self.report.el['button def_del'], section=self.search_area).click(1.5)
        self.report.be.button(ui_name=self.report.el['button def_del'], section=self.report.el['text dmc_title']).click(0.6)
        self.report.be.button(ui_name=self.report.el['button def_close'], section=self.search_area).click(1)
    
    def test_UmaTableSearch(self):
        self.reportSearchTemp()
