import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.netflow,
    pytest.mark.TestNetflowDefaultView
]
class TestNetflowDefaultView(unittest.TestCase):
    """
    Verify default view of Administrator - NetFlow page.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
            
    def test_netflowDefaultView(self):
        nf = NetFlow()

        self.step.genStep("Verify the title is '%s'." % nf.ens['text title'])
        assert_equal(nf.ens['text title'], nf.be.icon(attr=nf.ens['icon title']).text)

        self.step.genStep("Verify the default elements are displayed")
        for key,name in list(nf.be.dict_filter(nf.ens, ['def_', 'button', 'checkbox', 'inputbox']).items()):
            assert_true(nf.be.auto_detect(element_type=key, ui_name=name, ignore_hidden=True).is_displayed())
            
        self.step.genStep("Verify the help content")
        nf.be.text(ui_name=nf.ens['text help']).click(2)
        assert_true(nf.be.icon(attr=nf.ens['icon help_content']).is_displayed())
        nf.be.text(ui_name=nf.ens['text help']).click(2)
        assert_false(nf.be.icon(attr=nf.ens['icon help_content']).is_displayed())
        
        self.step.genStep("Verify buttons 'Apply', 'Cancel', 'Add' are disabled.")
        assert_false(nf.be.button(ui_name=nf.ens['button apply']).is_enabled())
        assert_false(nf.be.button(ui_name=nf.ens['button cancel']).is_enabled())
        assert_false(nf.be.button(ui_name=nf.ens['button def_add']).is_enabled())
        
        self.step.genStep("Verify 'Flow Exporting Enabled' is disabled")
        assert_false(nf.be.switch(ui_name=nf.ens['switch def_flow_exp_en'], ignore_hidden=True).value)
        
        self.step.genStep("Verify elements in 'Flow Export' section are disabled")
        assert_false(nf.be.inputbox(ui_name=nf.ens['inputbox def_active_flow_timeout']).is_enabled())
        assert_false(nf.be.inputbox(ui_name=nf.ens['inputbox def_ipfix_temp_timeout']).is_enabled())
        assert_false(nf.be.checkbox(ui_name=nf.ens['checkbox wan_tx'], ignore_hidden=True).is_enabled())
        assert_false(nf.be.checkbox(ui_name=nf.ens['checkbox wan_rx'], ignore_hidden=True, num=2).is_enabled())
        assert_false(nf.be.checkbox(ui_name=nf.ens['checkbox lan_tx'], ignore_hidden=True, num=3).is_enabled())
        assert_false(nf.be.checkbox(ui_name=nf.ens['checkbox lan_rx'], ignore_hidden=True, num=4).is_enabled())
        
        self.step.genStep("Verify the default values")
        assert_equal(nf.be.inputbox(ui_name=nf.ens['inputbox def_active_flow_timeout'], axes='following-sibling').value, '1')
        assert_equal(nf.be.inputbox(ui_name=nf.ens['inputbox def_ipfix_temp_timeout'], axes='following-sibling').value, '10')
        assert_true(nf.be.checkbox(ui_name=nf.ens['checkbox wan_tx'], ignore_hidden=True).value)
        assert_false(nf.be.checkbox(ui_name=nf.ens['checkbox wan_rx'], ignore_hidden=True, num=2).value)
        assert_false(nf.be.checkbox(ui_name=nf.ens['checkbox lan_tx'], ignore_hidden=True, num=3).value)
        assert_false(nf.be.checkbox(ui_name=nf.ens['checkbox lan_rx'], ignore_hidden=True, num=4).value)
        
        self.step.genStep("Add a collector")
        nf.be.switch(ui_name=nf.ens['switch def_flow_exp_en'], ignore_hidden=True).set(True)
        nf.tb.delete()
        nf.be.button(ui_name=nf.ens['button def_add']).click()
        nf.tb.set(value={nf.ens['table hdr_ip']:genIpAddr()[0]})
        nf.be.switch(ui_name=nf.ens['switch def_flow_exp_en'], ignore_hidden=True).set(False)
        
        self.step.genStep('Verify collector cannot be edited when "Flow Exporting Enabled" is unchecked')
        for i in nf.tb.header:
            assert_false(nf.tb.select(row=1, column=i)['editable'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
