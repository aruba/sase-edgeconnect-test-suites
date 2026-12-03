import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_add_pppoe_add
]
class TestPppoeAddPppoeAdd(unittest.TestCase):
    """
    VXOA-28198 [VXOA-Configuration-PPPoE]Verify the Add button work well in Add PPPoE
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfPppoe()

    def test_pppoeAddPppoeAdd(self):
        self.step.genStep("Click the 'Add' button")
        self.page.be.button(ui_name=self.page.el['button def_add']).click(2)

        self.step.genStep("Configure the testing data, and then click the apply button")
        ppp = str(random.randint(0,9))
        ppp_int = "ppp"+ppp
        username = genRandomChar(str_type = "alphabet",length=5)
        password = genRandomChar(str_type = "alphabet",length=5)
        ethernet_device = self.drive_data['ethernet_device'][random.randint(0,5)]
        lcp_failure = str(random.randint(0,9))
        lcp_interval = str(random.randint(1,30))
        dns_type = self.drive_data['dns_type'][random.randint(0,2)]
        dns1 = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        dns2 = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        connect_timeout = str(random.randint(1,30))
        connect_poll = str(random.randint(1,30))
        service_name = genRandomChar(str_type = "alphabet",length=5)
        acname = genRandomChar(str_type = "alphabet",length=5)
        #default_route = str(self.drive_data['default_route'][random.randint(0,1)])
        default_route = True

        self.page.be.select(ui_name=self.page.el['select a_p_pppoe_name'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(ppp)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_user_name'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(username)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_password'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(password)

        self.page.be.select(ui_name=self.page.el['select a_p_ethernet_device'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(ethernet_device)

        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_lcp_failure'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(lcp_failure)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_lcp_interval'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(lcp_interval)
        self.page.be.select(ui_name=self.page.el['select a_p_dns_type'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(dns_type)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_dns1'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(dns1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_dns2'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(dns2)

        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_connect_timeout'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(connect_timeout)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_connect_poll'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(connect_poll)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_service_name'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(service_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_acname'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(acname)

        self.page.be.checkbox(ui_name=self.page.el['checkbox a_p_default_route'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(default_route)

        self.page.be.button(ui_name=self.page.el['button a_p_add'], section=self.page.el['text a_p_add_pppoe']).click(2)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
        self.page.waitWaitingDialogInvisiable()

        self.step.genStep("Verify the UI data has been saved")
        rest_default_data = applianceGet(RestURL.PPPOE_CONFIG)
        self_rest = rest_default_data[ppp_int]["self"]
        assert_equal(ppp_int,self_rest)
        eth_rest = rest_default_data[ppp_int]["ETH"]
        assert_equal(ethernet_device,eth_rest)
        username_rest = rest_default_data[ppp_int]["USERNAME"]
        assert_equal(username,username_rest)

        lcp_failure_rest = rest_default_data[ppp_int]["LCP-FAILURE"]
        assert_equal(str(lcp_failure).strip(),str(lcp_failure_rest).strip())
        lcp_interval_rest = rest_default_data[ppp_int]["LCP-INTERVAL"]
        assert_equal(str(lcp_interval).strip(),str(lcp_interval_rest).strip())
        dns_type_rest = rest_default_data[ppp_int]["DNSTYPE"]
        assert_equal(dns_type,dns_type_rest)
        dns1_rest = rest_default_data[ppp_int]["DNS1"]
        assert_equal(dns1,dns1_rest)
        dns2_rest = rest_default_data[ppp_int]["DNS2"]
        assert_equal(dns2,dns2_rest)

        connect_timeout_rest = rest_default_data[ppp_int]["CONNECT_TIMEOUT"]
        assert_equal(str(connect_timeout).strip(),str(connect_timeout_rest).strip())
        connect_poll_rest = rest_default_data[ppp_int]["CONNECT_POLL"]
        assert_equal(str(connect_poll).strip(),str(connect_poll_rest).strip())
        service_name_rest = rest_default_data[ppp_int]["SERVICENAME"]
        assert_equal(service_name,service_name_rest)
        acname_rest = rest_default_data[ppp_int]["ACNAME"]
        assert_equal(acname,acname_rest)
        default_route_rest = rest_default_data[ppp_int]["DEFAULTROUTE"]
        assert_equal(default_route,default_route_rest)


    def tearDown(self):
        try:
            self.step.genStep("Delete the testing data")
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
