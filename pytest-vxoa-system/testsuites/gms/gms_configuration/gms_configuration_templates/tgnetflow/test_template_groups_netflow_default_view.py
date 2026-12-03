import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnetflow,
    pytest.mark.TestTGNetFlowDefaultView,
    pytest.mark.sanity_test
]
class TestTGNetFlowDefaultView(unittest.TestCase):
    """
    Verify NetFlow template in Default Template Group.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TGNetFlowDefaultView(self):
        tg = self.tg
        els = tg.be.el['gms_template_netflow']
        tg.tb(index=els['table clt'])
        self.step.genStep("Swtich to '%s'" % tg.be.el['gms_templates']['default_temp_group'])
        tg.switchTempGroup(tg.be.el['gms_templates']['default_temp_group'])
        
        self.step.genStep("Switch to '%s' template" % tg.be.el['gms_templates']["link tn_netflow"])
        tg.switchTemplate(tg.be.el['gms_templates']["link tn_netflow"])
        
        self.step.genStep('Verify these elements are dispalyed')
        for key,val in list(tg.be.dict_filter(els, ['text def_netflow_config', 'text def_collectors', 'text def_time_range', 'checkbox', 'inputbox', 'button add']).items()):
            self.step.genInfo("Check '%s' is displayed" % val)
            assert_true(tg.be.auto_detect(element_type=key, ui_name=val, ignore_hidden=True).is_displayed())
        
        self.step.genStep('Verify all the check boxes and input fields are disabled except for FEE.')
        for key,val in list(tg.be.dict_filter(els, ['wan_tx', 'wan_rx', 'lan_tx', 'lan_rx', 'active_flow_timeout', 'button add']).items()):
            self.step.genInfo("Check '%s' is disabled" % val)
            assert_false(tg.be.auto_detect(element_type=key, ui_name=val, ignore_hidden=True).is_enabled())
        self.step.genInfo("Check '%s' is enabled" % els['checkbox flow_exp_en'])
        assert_true(tg.be.checkbox(ui_name=els['checkbox flow_exp_en'], ignore_hidden=True).is_enabled())
        
        self.step.genStep('Verify the default values for the elements')
        self.step.genInfo('FEE is deselected')
        assert_false(tg.be.checkbox(ui_name=els['checkbox flow_exp_en'], ignore_hidden=True).value)
        self.step.genInfo('AFT is "1"')
        assert_equal(tg.be.inputbox(ui_name=els['inputbox active_flow_timeout'], ignore_hidden=True).value, '1')
        self.step.genInfo('Outbound WAN is selected')
        assert_true(tg.be.checkbox(ui_name=els['checkbox wan_tx'], num=1, ignore_hidden=True).value)
        self.step.genInfo('Inbound WAN is deselected')
        assert_false(tg.be.checkbox(ui_name=els['checkbox wan_rx'], num=2, ignore_hidden=True).value)
        self.step.genInfo('Inbound LAN is deselected')
        assert_false(tg.be.checkbox(ui_name=els['checkbox lan_tx'], num=3, ignore_hidden=True).value)
        self.step.genInfo('Outbound LAN  is deselected')
        assert_false(tg.be.checkbox(ui_name=els['checkbox lan_rx'], num=4, ignore_hidden=True).value)
        self.step.genInfo('Collectors table is empty')
        assert_equal(tg.tb.data(), [])
        
        self.step.genStep('Add a collector')
        tg.be.checkbox(ui_name=els['checkbox flow_exp_en'], ignore_hidden=True).set(True)
        tg.be.button(ui_name=els['button add']).click()
        tg.tb.set(value={els['table ip']:genIpAddr()[0]})
        tg.be.checkbox(ui_name=els['checkbox flow_exp_en'], ignore_hidden=True).set(False)
        
        self.step.genStep('Verify collector is not editable when FEE is disabled')
        for i in tg.tb.header:
            assert_false(tg.tb.select(row=1, column=i)['editable'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
