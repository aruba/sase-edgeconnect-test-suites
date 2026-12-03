import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.netflow,
    pytest.mark.TestNetflowNegValues
]
class TestNetflowNegValues(unittest.TestCase):
    """
    NetFlow negative test.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def __verify(self):
        assert_true(self.nf.be.text(ui_name=self.alert).is_displayed())
        assert_false(self.add_btn.is_enabled())
        assert_false(self.apply_btn.is_enabled())
        assert_true(self.cancel_btn.is_enabled())
        self.cancel_btn.click()
    
    def test_netflowNegValues(self):
        self.nf = NetFlow()
        self.apply_btn = self.nf.be.button(ui_name=self.nf.ens['button apply'])
        self.add_btn = self.nf.be.button(ui_name=self.nf.ens['button def_add'])
        self.cancel_btn = self.nf.be.button(ui_name=self.nf.ens['button cancel'])
        self.timeout_ipt = self.nf.be.inputbox(ui_name=self.nf.ens['inputbox def_active_flow_timeout'], ignore_hidden=True)
        self.ipfix = self.nf.be.inputbox(ui_name=self.nf.ens['inputbox def_ipfix_temp_timeout'], ignore_hidden=True)
        
        self.nf.be.switch(ui_name=self.nf.ens['switch def_flow_exp_en'], ignore_hidden=True).set(True)
        self.nf.tb.delete()
        self.apply_btn.click()
        self.nf.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify error message is displayed when invalid '%s' is set" % self.nf.ens['inputbox def_active_flow_timeout'])
        self.timeout_ipt.set('\ue003')
        self.alert = self.nf.ens['text invalid_timeout']
        self.__verify()
        
        self.timeout_ipt.set(random.choice(list(range(-65536, 1))+list(range(31, 65535))))
        self.__verify()
        
        self.timeout_ipt.set(genRandomChar(length=1))
        self.__verify()

        self.step.genStep("Verify error message is displayed when invalid '%s' is set" % self.nf.ens['inputbox def_ipfix_temp_timeout'])
        self.ipfix.set('\ue003')
        self.alert = self.nf.ens['text invalid_ipfix']
        self.__verify()

        self.ipfix.set(random.choice(list(range(-65536, 1)) + list(range(1441, 65535))))
        self.__verify()

        self.ipfix.set(genRandomChar(length=1))
        self.__verify()

        self.step.genStep("Verify at least one traffic type should be selected")
        orig_rest = self.nf.parseNetFlowRest()
        for key,el in list(self.nf.be.dict_filter(self.nf.ens, ['wan_', 'lan_']).items()):
            self.nf.be.checkbox(ui_name=el, ignore_hidden=True).set(False)
        self.apply_btn.click()
        assert_true(self.nf.be.text(ui_name=self.nf.ens['text invalid_traffic_type']).is_displayed())
        assert_equal(orig_rest, self.nf.parseNetFlowRest())
        self.cancel_btn.click()
        
        self.step.genStep("Verify error message is displayed when invalid IP is set")
        self.nf.tb.delete()
        self.add_btn.click()
        self.nf.tb.set(value={self.nf.ens['table hdr_ip']:'\ue003'})
        self.alert = self.nf.ens['text invalid_ip']
        self.__verify()
        
        self.add_btn.click()
        self.nf.tb.set(value={self.nf.ens['table hdr_ip']:"%s.%s" % (random.randint(0,256), random.randint(0,256))})
        self.__verify()
        
        self.add_btn.click()
        self.nf.tb.set(value={self.nf.ens['table hdr_ip']:"127.%s.%s.%s" % (random.randint(0,255), random.randint(0,255), random.randint(0,255))})
        self.alert = self.nf.ens['text loopback_ip']
        self.__verify()
        
        self.add_btn.click()
        self.nf.tb.set(value={self.nf.ens['table hdr_ip']:"224.%s.%s.%s" % (random.randint(0,255), random.randint(0,255), random.randint(0,255))})
        self.alert = self.nf.ens['text multicast_ip']
        self.__verify()
        
        self.step.genStep("Verify error message is displayed when invalid port is set")
        self.add_btn.click()
        self.nf.tb.set(value={self.nf.ens['table hdr_port']:'\ue003'})
        self.alert = self.nf.ens['text invalid_port']
        self.__verify()
        
        self.add_btn.click()
        self.nf.tb.set(value={self.nf.ens['table hdr_port']:genRandomChar(length=1)})
        self.__verify()
        
        self.add_btn.click()
        self.nf.tb.set(value={self.nf.ens['table hdr_port']:random.choice(list(range(-65535, 1)) + list(range(65536, 99999)))})
        self.__verify()
        
        self.step.genStep("Verify error message is displayed when duplicated ip/port are set")
        dup_ip = genIpAddr()[0]
        dup_port = random.randint(1,65535)
        self.add_btn.click()
        self.nf.tb.set(value={self.nf.ens['table hdr_ip']:dup_ip, self.nf.ens['table hdr_port']:dup_port})
        self.add_btn.click()
        self.nf.tb.set(value={self.nf.ens['table hdr_ip']:dup_ip, self.nf.ens['table hdr_port']:dup_port})
        self.alert = self.nf.ens['text dup_ip_port']
        self.__verify()
        
    def tearDown(self):
        try:
            self.nf.be.switch(ui_name=self.nf.ens['switch def_flow_exp_en']).set(False)
            self.apply_btn.click()
            self.nf.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
