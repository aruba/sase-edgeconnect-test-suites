import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.datetime,
    pytest.mark.test_datetime_invalid_ip
]
class TestDateTimeInvalidIP(unittest.TestCase):
    """
    Verify the message is correct when applying invalid IP. 
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_DateTimeInvalidIP(self):
        dt = DateTime()
        self.step.genStep("Select the NTP mode.")
        dt.be.radiobutton(ui_name=dt.els['radiobutton def_ntp'], ignore_hidden=True).set(True)
        global_msg = dt.be.icon(attr=dt.be.el['common_element']['icon global_msg'])
        
        self.step.genStep("Remove All NTP server, and verify message")
        dt.tb.delete()
        dt.be.button(ui_name=dt.els['button apply']).click()
        assert_true(global_msg.is_displayed())
        assert_equal(global_msg.text, dt.els['text no_ntp_message'])
        
        dt.be.button(ui_name=dt.els['button def_add']).click()
        
        neg_vals = [-1, genRandomChar('spec_char', 6), '\ue003']
        for neg in neg_vals:
            self.step.genStep("Testing invalid value: %s" % neg)
            dt.tb.set(row=1, value={dt.els['table hdr_server']: neg})
            assert_true(global_msg.is_displayed())
            if neg == '\ue003':
                assert_equal(global_msg.text, dt.els['text invalid_ip2'])
            else:
                assert_equal(global_msg.text, dt.els['text invalid_ip'])
            assert_false(dt.be.button(ui_name=dt.els['button apply']).is_enabled())
            assert_true(dt.be.button(ui_name=dt.els['button cancel']).is_enabled())
        
        #Disable these verify for bug VXOA-30186.
        #invalid_ip = '<redacted-ip>'
        #self.step.genStep("Testing invalid value: %s" % invalid_ip)
        #dt.tb.set(row=1, value={dt.els['table hdr_server']: invalid_ip})
        #assert_true(global_msg.is_displayed())
        #assert_equal(global_msg.text, dt.els['text invalid_ip_loopback'])
        #assert_false(dt.be.button(ui_name=dt.els['button apply']).is_enabled())
        #assert_true(dt.be.button(ui_name=dt.els['button cancel']).is_enabled())
        
        #invalid_ip = '<redacted-ip>'
        #self.step.genStep("Testing invalid value: %s" % invalid_ip)
        #dt.tb.set(row=1, value={dt.els['table hdr_server']: invalid_ip})
        #assert_true(global_msg.is_displayed())
        #assert_equal(global_msg.text, dt.els['text invalid_ip_multicast'])
        #assert_false(dt.be.button(ui_name=dt.els['button apply']).is_enabled())
        #assert_true(dt.be.button(ui_name=dt.els['button cancel']).is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
