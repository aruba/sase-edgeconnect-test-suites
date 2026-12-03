import pytest
from api.common.apmgm_dependency import *
from api.common.appliancerestsession import applianceGet, RestURL

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.management_ip_hostname,
    pytest.mark.test_mgmtip_input_validation
]
class TestMgmtipInputValidation(unittest.TestCase):
    """
    Verify the invalid input of fields on the page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_mgmtipInputValidation(self):
        #get the default value
        mgmtip = AdminMgmtip()
        rest_data = applianceGet(RestURL.MANAGE_INTERFACE)
        hostname = rest_data["hostname"]
        ip = rest_data["mgmt0"]["ipv4"]["ip"]
        mask = str(rest_data["mgmt0"]["ipv4"]["mask"])
        nextip = rest_data["mgmt0"]["ipv4"]["defaultGateway"]
        
        self.step.genStep("Verify the invalid hostname is not accepted.")
        #input a long string
        mgmtip.be.inputbox(ui_name=mgmtip.el['inputbox appliance_hostname']).set(genRandomChar('alphabet', 70))
        assert_true(mgmtip.be.text(ui_name=mgmtip.el['text invalid_hostname']).is_displayed())
        assert_true(mgmtip.be.text(ui_name=mgmtip.el['text hostname_too_long']).is_displayed())
        #input a string with special character
        mgmtip.be.inputbox(ui_name=mgmtip.el['inputbox appliance_hostname']).set(genRandomChar('spec_char', 3))
        assert_true(mgmtip.be.text(ui_name=mgmtip.el['text invalid_hostname']).is_displayed())
        assert_true(mgmtip.be.text(ui_name=mgmtip.el['text contain_spec_char']).is_displayed())
        #clear the inputbox
        mgmtip.be.inputbox(ui_name=mgmtip.el['inputbox appliance_hostname']).set('')
        assert_true(mgmtip.be.text(ui_name=mgmtip.el['text field_is_required']).is_displayed())
        assert_false(mgmtip.be.button(ui_name=mgmtip.el['button def_apply']).is_enabled())
        assert_true(mgmtip.be.button(ui_name=mgmtip.el['button def_cancel']).is_enabled())
        mgmtip.be.button(ui_name=mgmtip.el['button def_cancel']).click(2)
        assert_equal(mgmtip.be.inputbox(ui_name=mgmtip.el['inputbox appliance_hostname']).value, hostname)
        
        self.step.genStep("Verify the invalid table value is not accepted.")
        mgmtip.tb.set(row=1,value={mgmtip.el['table dhcp']:False})
        mgmtip.tb.set(row=1,value={mgmtip.el['table hdr_ipaddr']: ip[0:ip.rfind('.')+1] + genRandomChar('spec_char', 1)})
        assert_true(mgmtip.be.text(ui_name=mgmtip.el['text ip_not_valid']).is_displayed())
        mgmtip.tb.set(row=1,value={mgmtip.el['table hdr_ipaddr']: [ip,genRandomChar('spec_char', 1)]})
        assert_true(mgmtip.be.text(ui_name=mgmtip.el['text mask_not_valid']).is_displayed())
        mgmtip.tb.set(row=1,value={mgmtip.el['table hdr_ipaddr']: [ip,mask]})
        mgmtip.tb.set(row=1,value={mgmtip.el['table hdr_nextip']: nextip[0:nextip.rfind('.')+1] + genRandomChar('spec_char', 1)})
        mgmtip.be.button(ui_name=mgmtip.el['button def_apply']).click(1)
        assert_true(mgmtip.be.text(ui_name=mgmtip.el['text ip_not_valid']).is_displayed())
        while True:
            tmpip = genIpAddr(1)[0]
            if cmp(tmpip[0:tmpip.rfind('.')], ip[0:ip.rfind('.')] != 1):
                break
        mgmtip.tb.set(row=1,value={mgmtip.el['table hdr_nextip']: tmpip})
        mgmtip.be.button(ui_name=mgmtip.el['button def_apply']).click(2)
        assert_true(mgmtip.be.text(ui_name=mgmtip.el['text subnet_error_msg']).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
