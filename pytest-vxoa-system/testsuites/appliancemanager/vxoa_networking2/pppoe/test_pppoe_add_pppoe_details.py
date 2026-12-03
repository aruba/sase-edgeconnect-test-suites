import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_add_pppoe_details
]
class TestPppoeAddPppoeDetails(unittest.TestCase):
    """
    VXOA-28206 [VXOA-Configuration-PPPoE]Verify the details link work well
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfPppoe()

    def test_pppoeAddPppoeDetails(self):
        self.step.genStep("Delete the testing data")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
        time.sleep(3)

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
        time.sleep(3)

        self.step.genStep("Click the 'Details', verify the UI data has been saved")
        self.page.tb.select(column=self.page.el['table def_details'],row=1,click=1)
        details_pppoe_name = self.page.be.icon(attr=self.page.el['icon details_pppoe_name']).text
        assert_equal(ppp_int,details_pppoe_name)

        details_username = self.page.be.icon(attr=self.page.el['icon details_username']).text
        assert_equal(username,details_username)

        details_eth = self.page.be.icon(attr=self.page.el['icon details_eth']).text
        assert_equal(ethernet_device,details_eth)
        details_lcp_failure = self.page.be.icon(attr=self.page.el['icon details_lcp_failure']).text
        assert_equal(lcp_failure,details_lcp_failure)
        details_lcp_interval = self.page.be.icon(attr=self.page.el['icon details_lcp_interval']).text
        assert_equal(lcp_interval,details_lcp_interval)
        deatils_dns_type = self.page.be.icon(attr=self.page.el['icon deatils_dns_type']).text
        assert_equal(dns_type,deatils_dns_type)
        details_dns1 = self.page.be.icon(attr=self.page.el['icon details_dns1']).text
        assert_equal(dns1,details_dns1)
        details_dns2 = self.page.be.icon(attr=self.page.el['icon details_dns2']).text
        assert_equal(dns2,details_dns2)

        details_connect_timeout = self.page.be.icon(attr=self.page.el['icon details_connect_timeout']).text
        assert_equal(connect_timeout,details_connect_timeout)
        details_servicename = self.page.be.icon(attr=self.page.el['icon details_servicename']).text
        assert_equal(service_name,details_servicename)
        details_acname = self.page.be.icon(attr=self.page.el['icon details_acname']).text
        assert_equal(acname,details_acname)
        details_defaultRoute = self.page.be.icon(attr=self.page.el['icon details_defaultroute']).text
        assert_equal(str(default_route).lower(),details_defaultRoute.lower())

    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button close'],section=self.page.el['text pppoe_details']).click(2)
            self.step.genStep("Delete the testing data")
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
