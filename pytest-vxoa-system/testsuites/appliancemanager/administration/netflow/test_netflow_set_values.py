import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.netflow,
    pytest.mark.TestNetflowSetValues
]
class TestNetflowSetValues(unittest.TestCase):
    """
    Verify NetFlow can be set correctly.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    @property
    def __flowExport(self):
        return self.nf.be.switch(ui_name=self.nf.ens['switch def_flow_exp_en'], ignore_hidden=True)
    
    @property
    def __activeTimeout(self):
        return self.nf.be.inputbox(ui_name=self.nf.ens['inputbox def_active_flow_timeout'], ignore_hidden=True, axes='following-sibling')

    @property
    def __ipfixTimeout(self):
        return self.nf.be.inputbox(ui_name=self.nf.ens['inputbox def_ipfix_temp_timeout'], ignore_hidden=True, axes='following-sibling')
        
    @property
    def __wanTx(self):
        return self.nf.be.checkbox(ui_name=self.nf.ens['checkbox wan_tx'], ignore_hidden=True)
        
    @property
    def __wanRx(self):
        return self.nf.be.checkbox(ui_name=self.nf.ens['checkbox wan_rx'], ignore_hidden=True, num=2)
        
    @property
    def __lanTx(self):
        return self.nf.be.checkbox(ui_name=self.nf.ens['checkbox lan_tx'], ignore_hidden=True, num=3)
        
    @property
    def __lanRx(self):
        return self.nf.be.checkbox(ui_name=self.nf.ens['checkbox lan_rx'], ignore_hidden=True, num=4)
        
    @property
    def __add(self):
        return self.nf.be.button(ui_name=self.nf.ens['button def_add'])
        
    @property
    def __apply(self):
        return self.nf.be.button(ui_name=self.nf.ens['button apply'])
        
    @property
    def __cancel(self):
        return self.nf.be.button(ui_name=self.nf.ens['button cancel'])
        
    def test_netflowSetValues(self):
        self.nf = NetFlow()
        orig_timeout = self.__activeTimeout.value
        orig_ipfix = self.__ipfixTimeout.value
        orig_wantx = self.__wanTx.value
        orig_wanrx = self.__wanRx.value
        orig_lantx = self.__lanTx.value
        orig_lanrx = self.__lanRx.value
        
        self.step.genStep("Click check box 'Flow Exporting Enabled'.")
        self.__flowExport.set(True)
        
        self.step.genStep("Verify all traffic type options are enabled.")
        assert_true(self.__add.is_enabled())
        assert_true(self.__activeTimeout.is_enabled())
        assert_true(self.__ipfixTimeout.is_enabled())
        assert_true(self.__wanTx.is_enabled())
        assert_true(self.__wanRx.is_enabled())
        assert_true(self.__lanTx.is_enabled())
        assert_true(self.__lanRx.is_enabled())
        
        self.step.genStep("Set the timeout value of active flow.")
        set_timeout = str(random.choice(list(range(0,int(orig_timeout))) + list(range(int(orig_timeout)+1, 31))))
        set_ipfix = str(random.choice(list(range(0, int(orig_timeout))) + list(range(int(orig_timeout)+1, 1441))))
        self.__activeTimeout.set(set_timeout)
        self.__ipfixTimeout.set(set_ipfix)
        
        self.step.genStep("Change all traffic type options.")
        self.__wanTx.set(not orig_wantx)
        self.__wanRx.set(not orig_wanrx)
        self.__lanTx.set(not orig_lantx)
        self.__lanRx.set(not orig_lanrx)
        
        self.step.genStep('Click "Add" button.')
        self.nf.tb.delete()
        self.__add.click(1)
        
        self.step.genStep('Verify a collector should be auto populated and the default port is 2055.')
        assert_equal([['', '2055']], self.nf.tb.data([self.nf.ens['table hdr_ip'], self.nf.ens['table hdr_port']]))
        
        self.step.genStep('Set an ip and port for the collector.')
        set_clt = [genIpAddr()[0], str(random.randint(0,65535))]
        self.nf.tb.set(value={self.nf.ens['table hdr_ip']:set_clt[0], self.nf.ens['table hdr_port']:set_clt[1]})
        
        self.step.genStep('Verify "Apply" button is enabled.')
        assert_true(self.__apply.is_enabled())
        
        self.step.genStep('Click "Apply" button.')
        self.__apply.click()
        self.nf.waitWaitingDialogInvisiable()
        assert_true(self.nf.be.text(ui_name=self.nf.ens['text apply_msg']).is_displayed())
        
        self.step.genStep('Verify all the above setting can be set successfully.')
        rest_data = self.nf.parseNetFlowRest()
        assert_true(rest_data['Flow Exporting Enabled'])
        assert_equal(rest_data['Active Flow Timeout'], set_timeout)
        assert_equal(rest_data['WAN Tx'], not orig_wantx)
        assert_equal(rest_data['WAN Rx'], not orig_wanrx)
        assert_equal(rest_data['LAN Tx'], not orig_lantx)
        assert_equal(rest_data['LAN Rx'], not orig_lanrx)
        assert_true(set_clt in rest_data['Collectors'])
        
        self.step.genStep('Change the settings')
        self.__activeTimeout.set(orig_timeout)
        self.__ipfixTimeout.set(orig_ipfix)
        self.__wanTx.set(orig_wantx)
        self.__wanRx.set(orig_wanrx)
        self.__lanTx.set(orig_lantx)
        self.__lanRx.set(orig_lanrx)
        
        self.step.genStep('Click icon "X".')
        self.nf.tb.delete()
        assert_true(set_clt not in self.nf.tb.data([self.nf.ens['table hdr_ip'], self.nf.ens['table hdr_port']]))
        
        self.step.genStep('"Cancel" button is enabled.')
        assert_true(self.__cancel.is_enabled())
        
        self.step.genStep('Click "Cancel" button.')
        self.__cancel.click()
        
        self.step.genStep('The settings are restored.')
        assert_equal(rest_data['Active Flow Timeout'], set_timeout)
        assert_equal(rest_data['WAN Tx'], not orig_wantx)
        assert_equal(rest_data['WAN Rx'], not orig_wanrx)
        assert_equal(rest_data['LAN Tx'], not orig_lantx)
        assert_equal(rest_data['LAN Rx'], not orig_lanrx)
        
        self.step.genStep('The collector appears again.')
        assert_true(set_clt in self.nf.tb.data([self.nf.ens['table hdr_ip'], self.nf.ens['table hdr_port']]))
        
        self.step.genStep('Click "Add" button again.')
        self.__add.click()
        
        self.step.genStep('Verify the status of "Add" button is disabled.')
        assert_false(self.__add.is_enabled())
        
        self.step.genStep('Restore the setting to default and save it.')
        self.__activeTimeout.set(orig_timeout)
        self.__ipfixTimeout.set(orig_ipfix)
        self.__wanTx.set(orig_wantx)
        self.__wanRx.set(orig_wanrx)
        self.__lanTx.set(orig_lantx)
        self.__lanRx.set(orig_lanrx)
        self.nf.tb.delete()
        self.__flowExport.set(False)
        self.__apply.click()
        self.nf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the setting can be changed successfully.')
        rest_data = self.nf.parseNetFlowRest()
        assert_false(rest_data['Flow Exporting Enabled'])
        assert_equal(rest_data['Active Flow Timeout'], orig_timeout)
        assert_equal(rest_data['WAN Tx'], orig_wantx)
        assert_equal(rest_data['WAN Rx'], orig_wanrx)
        assert_equal(rest_data['LAN Tx'], orig_lantx)
        assert_equal(rest_data['LAN Rx'], orig_lanrx)
        assert_false(rest_data['Collectors'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
