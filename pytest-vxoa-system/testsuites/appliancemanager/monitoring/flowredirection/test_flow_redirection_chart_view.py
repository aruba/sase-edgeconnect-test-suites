import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.flowredirect,
    pytest.mark.test_FlowRedirectChartView
]
class TestFlowRedirectChartView(unittest.TestCase):
    """
    Verify the 'Chart' view of Monitoring - Flow Redirection
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    
    def test_FlowRedirectChartView(self):
        self.conf = FlowRedirection()
        self.conf.be.checkbox(ui_name=self.conf.el['checkbox def_enable']).set(True)
        self.conf.tb.delete()
        self.conf.be.button(ui_name=self.conf.el['button def_apply']).click(5)
        
        self.page = FlowRedirect()
        self.step.genStep("Verify Text '%s' is displayed in %s View when no peer is added" % (self.page.el['text def_no_data'], self.page.el['button def_chart']))
        self.page.be.button(ui_name=self.page.el['button def_chart']).click(5)
        assert_true(self.page.be.text(ui_name=self.page.el['text no_data']).is_displayed())
        
        self.step.genStep("Add two peers in the config")
        ips = genIpAddr(qty=2)
        self.__add_peers(ips=ips)
        self.step.genStep("Verify two peers are listed in the selection '%s'" % self.page.el['select chart_peer_ip'])
        self.page.menu.select()
        self.page.be.button(ui_name=self.page.el['button def_chart']).click(5)
        option = self.page.be.select(ui_name=self.page.el['select chart_peer_ip']).options
        assert_equal(sorted(option), sorted(ips))
        
        for key,val in list(self.page.be.dict_filter(self.page.el, ['text chart_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val).is_displayed())
        
    def __add_peers(self, ips=None):
        self.conf.menu.select()
        for ip in ips:
            self.conf.be.button(ui_name=self.conf.el['button def_add_entry']).click(1)
            self.conf.tb.set(value={self.conf.el['table peer_ip']:ip})
        self.conf.be.button(ui_name=self.conf.el['button def_apply']).click(5)

    def tearDown(self):
        try:
            self.conf.menu.select()
            self.conf.be.checkbox(ui_name=self.conf.el['checkbox def_enable']).set(False)
            self.conf.tb.delete()
            self.conf.be.button(ui_name=self.conf.el['button def_apply']).click(5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
        
