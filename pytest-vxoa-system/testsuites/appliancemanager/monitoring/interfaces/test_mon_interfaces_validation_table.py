import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.interfaces,
    pytest.mark.test_mon_interfaces_valid_table
]
class TestMonInterfacesValidTable(unittest.TestCase):
    """
    sel-635:Validation in "Table" view
    author: tjiaen
    """     
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = MonInterfaces()
    
    def test_monInterfacesValidTable(self):
        self.step.genStep("Wait 2 minutes then click 'Refresh' button")
        b_data = self.page.tb.data()
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(1)
        time.sleep(120)
        assert_true(self.page.be.text(ui_name=self.page.el['text refresh_min_msg'] % 2).is_displayed())
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(1)
        b_data_r = self.page.tb.data()
        self.step.genStep("Verify the number of each is at least equal or greater than those before refreshing")
        for i,j in zip(b_data,b_data_r):
            col = 1
            for m,n in zip(i,j):
                if col == 1:
                    assert_equal(m,n)
                else:
                    assert_true(int(n.replace(',','')) >= int(m.replace(',','')))
                col = col + 1
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        b_data = self.page.tb.data()
        self.step.genStep("Choose 'MBytes/KPts' and verify the headers")
        self.page.be.radiobutton(ui_name=self.page.el['radiobutton mbytes'], axes='preceding-sibling', ignore_hidden=True).click()
        mb_data = self.page.tb.data()
        exp_hdr = list(self.page.be.dict_filter(self.page.el, ['table t_']).values())
        act_hdr = self.page.tb.header
        self.step.genStep("Verify the table header is correct.")
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        self.step.genStep("Verify the data is consistent after unit transformation")
        for i,j in zip(b_data,mb_data):
            col = 1;
            for m,n in zip(i,j):
                if col == 1:
                    assert_equal(m,n)
                elif col < 4:
                    assert_true(int(n.replace(',','')) - 1 <= int(round(float(m.replace(',',''))/1000000)))
                else:
                    assert_true(int(n.replace(',','')) - 1 <= int(round(float(m.replace(',',''))/1000)))
                col = col + 1
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
