import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_edit_modify
]
class TestPppoeEditModify(unittest.TestCase):
    """
    VXOA-28203 [VXOA-Configuration-PPPoE]Verify the Modify button work well in Edit link page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfPppoe()

    def test_pppoeEditModify(self):
        self.step.genStep("Delete the testing data")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
        self.page.waitWaitingDialogInvisiable()
        time.sleep(3)

        self.step.genStep("Click the 'Add' button")
        self.page.be.button(ui_name=self.page.el['button def_add']).click(2)

        self.step.genStep("Configure the testing data")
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

        self.step.genStep("click the 'Edit' updated the testing data and then click the 'Modify' button")
        self.page.tb.select(column=self.page.el['table def_edit'],row=1,click=1)
        username_2 = genRandomChar(str_type = "alphabet",length=5)
        password_2 = genRandomChar(str_type = "alphabet",length=5)
        ethernet_device_2 = self.drive_data['ethernet_device'][random.randint(0,5)]
        lcp_failure_2 = str(random.randint(0,9))
        lcp_interval_2 = str(random.randint(1,30))
        dns_type_2 = self.drive_data['dns_type'][random.randint(0,2)]
        dns1_2 = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        dns2_2 = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        connect_timeout_2 = str(random.randint(1,30))
        connect_poll_2 = str(random.randint(1,30))
        service_name_2 = genRandomChar(str_type = "alphabet",length=5)
        acname_2 = genRandomChar(str_type = "alphabet",length=5)
        #default_route = str(self.drive_data['default_route'][random.randint(0,1)])
        default_route_2 = True

        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_user_name'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(username_2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_password'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(password_2)
        self.page.be.select(ui_name=self.page.el['select a_p_ethernet_device'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(ethernet_device_2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_lcp_failure'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(lcp_failure_2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_lcp_interval'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(lcp_interval_2)
        self.page.be.select(ui_name=self.page.el['select a_p_dns_type'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(dns_type_2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_dns1'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(dns1_2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_dns2'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(dns2_2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_connect_timeout'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(connect_timeout_2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_connect_poll'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(connect_poll_2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_service_name'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(service_name_2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_acname'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(acname_2)
        self.page.be.checkbox(ui_name=self.page.el['checkbox a_p_default_route'], section=self.page.el['text modify_pppoe'],axes="following-sibling").set(default_route_2)

        self.page.be.button(ui_name=self.page.el['button modify'], section=self.page.el['text modify_pppoe']).click(2)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
        self.page.waitWaitingDialogInvisiable()
        time.sleep(3)
        self.page.tb.select(column=self.page.el['table def_edit'],row=1,click=1)

        self.step.genStep("Get the UI values in the page of 'Modify PPPoE' after clicking the button 'Modify'")
        now_ppp_int = self.page.be.inputbox(ui_name=self.page.el['inputbox pppoe_name'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_username = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_user_name'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        #now_password = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_password'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_ethernet_device = self.page.be.select(ui_name=self.page.el['select a_p_ethernet_device'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_lcp_failure = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_lcp_failure'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_lcp_interval = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_lcp_interval'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_dns_type = self.page.be.select(ui_name=self.page.el['select a_p_dns_type'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_dns1 = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_dns1'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_dns2 = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_dns2'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_connect_timeout = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_connect_timeout'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_connect_poll = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_connect_poll'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_service_name = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_service_name'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_acname = self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_acname'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value
        now_default_route = self.page.be.checkbox(ui_name=self.page.el['checkbox a_p_default_route'], section=self.page.el['text modify_pppoe'],axes="following-sibling").value

        self.step.genStep("Verify the UI data has been updated")
        assert_equal(ppp_int,now_ppp_int)
        assert_equal(username_2,now_username)
        assert_equal(ethernet_device_2,now_ethernet_device)
        assert_equal(lcp_failure_2,now_lcp_failure)
        assert_equal(lcp_interval_2,now_lcp_interval)
        assert_equal(dns_type_2,now_dns_type)
        assert_equal(dns1_2,now_dns1)
        assert_equal(dns2_2,now_dns2)
        assert_equal(connect_timeout_2,now_connect_timeout)
        assert_equal(connect_poll_2,now_connect_poll)
        assert_equal(service_name_2,now_service_name)
        assert_equal(acname_2,now_acname)
        assert_equal(default_route_2,now_default_route)

    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button close'],section=self.page.el['text modify_pppoe']).click(2)
            self.step.genStep("Delete the testing data")
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
