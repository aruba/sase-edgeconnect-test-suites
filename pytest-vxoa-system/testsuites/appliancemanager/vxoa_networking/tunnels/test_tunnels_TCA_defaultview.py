import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.TestTunnelsTCA_defaultview
]
class TestTunnelsTCA(unittest.TestCase):
    """
    Verify the default view of Tunnel TCA is correct
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        sps = GmsTestGlobals().getTestbed().SPs()
        spsessions = [ApplianceSession(x) for x in sps]
        resetTunnel(spsessions, sps)
        assert_true(Login().login())
        self.page = ConfTunnels()
        time.sleep(5)
        self.page.be.icon(attr=self.page.el['icon tca'], attr_partial=False).click(2)
        
    def __get_table_header(self):
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table tca_hdr_']).values())]
        tca_table = self.page.tb(table=self.page.el['section tca'])
        self.act_hdrs = [[x for x in tca_table.header if x]]
            
        for exp_hdr, act_hdr in zip(self.exp_hdrs,self.act_hdrs):
            self.step.genStep("Verify the table header is correct.")
            self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
            assert_equal(sorted(exp_hdr),sorted(act_hdr))
                
    def test_tunnelsTCAdefaultview(self):
        self.step.genStep('Verify title is correct.')
        assert_true(self.page.be.text(ui_name=self.page.el['section tca']).is_displayed())
        
        self.step.genStep("verify the button 'ok' 'cancel' 'reset to default' is displayed")
        assert_true(self.page.be.button(ui_name=self.page.el['button ok'], section=self.page.el['section tca']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button tca_cancel'], section=self.page.el['section tca']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button resettodefault'], section=self.page.el['section tca']).is_displayed())
        
        self.step.genStep('Verify table is display')
        self.__get_table_header()
        
        self.step.genStep('The dailog will be closed after clicking the button close')
        tca_element = self.page.be.text(ui_name=self.page.el['section tca'])
        assert_true(tca_element.is_existed())
        self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['section tca']).click()
        time.sleep(30)
        #assert_false(tca_element.is_existed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


