import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.pingtraceroute,
    pytest.mark.test_pingtraceroute_traceroute
]
class TestPingTracerouteTraceroute(unittest.TestCase):
    """
    Verify the traceroute functions correctly in Ping/Traceroute page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def __verifyStatus(self, status, extra_btn):
        self.step.genStep("Verify status of inputbox textarea and buttons")
        assert_equal(self.pt.be.inputbox(ui_name=self.pt.el['inputbox def_ip_hostname']).is_enabled(), status[0])
        assert_equal(self.pt.be.textarea(ui_name=self.pt.el['textarea def_options']).is_enabled(), status[1])
        assert_equal(self.pt.be.button(ui_name=self.pt.el['button def_cancel']).is_enabled(), status[2])
        assert_equal(self.pt.be.button(ui_name=extra_btn, ignore_hidden=True).is_enabled(), status[3])
    
    def __verifyOutput(self):
        self.step.genStep("Verify the output of traceroute")
        traceroute_output = self.pt.be.textarea(ui_name=self.pt.el['textarea def_output']).value
        assert_true(re.search(self.pt.el['text traceroute_pattern'], traceroute_output))
    
    def __verifyActiveButton(self, button):
        section = self.pt.be.icon(attr=self.pt.el['icon fetchfilter']).xpath
        act_btn = self.pt.be.icon(attr=self.pt.be.el['common_element']['icon active_status'], section=section, ignore_hidden=True).text
        assert_equal(act_btn, button)
    
    def test_PingTracerouteTraceroute(self):
        self.pt = PingTraceroute()
        self.step.genStep("Click 'Traceroute' button, and verify the button is active")
        self.pt.be.button(ui_name=self.pt.el['button def_traceroute']).click(1)
        self.__verifyActiveButton(self.pt.el['button def_traceroute'])
        
        for ip_hostname in self.drive_data['ip_hostname']:
            self.step.genStep("Input IP/Hostname %s" % ip_hostname)
            self.pt.be.inputbox(ui_name=self.pt.el['inputbox def_ip_hostname']).set(ip_hostname)
            self.__verifyStatus([True, True, True, True], self.pt.el['button def_start'])
            self.step.genStep("Click Cancel button and verify")
            self.pt.be.button(ui_name=self.pt.el['button def_cancel']).click(1)
            assert_false(self.pt.be.inputbox(ui_name=self.pt.el['inputbox def_ip_hostname']).value)
            self.__verifyActiveButton(self.pt.el['button def_ping'])
            self.__verifyStatus([True, True, False, False], self.pt.el['button def_start'])
            self.step.genStep("Click 'Traceroute' button again")
            self.pt.be.button(ui_name=self.pt.el['button def_traceroute']).click(1)
            self.step.genStep("Input IP/Hostname %s again" % ip_hostname)
            self.pt.be.inputbox(ui_name=self.pt.el['inputbox def_ip_hostname']).set(ip_hostname)
            self.pt.be.textarea(ui_name=self.pt.el['textarea def_options']).set(self.drive_data['traceroute_option'][0])
            self.__verifyStatus([True, True, True, True], self.pt.el['button def_start'])
            self.step.genStep("Click Start button")
            self.pt.be.button(ui_name=self.pt.el['button def_start'], ignore_hidden=True).click(2)
            self.__verifyStatus([False, False, False, True], self.pt.el['button stop'])
            self.step.genStep("Click Stop button and verify")
            self.pt.be.button(ui_name=self.pt.el['button stop'], ignore_hidden=True).click(1)
            self.__verifyStatus([True, True, True, True], self.pt.el['button def_start'])
            msg_bar = self.pt.be.icon(attr=self.pt.be.el['common_element']['icon global_msg'])
            assert_true(msg_bar.is_displayed())
            assert_true(re.search(self.pt.el['text stop_pattern'], msg_bar.text))
            self.__verifyOutput()
            self.step.genStep("Click Start button and wait")
            self.pt.be.button(ui_name=self.pt.el['button def_start'], ignore_hidden=True).click(1)
            self.__verifyStatus([False, False, False, True], self.pt.el['button stop'])
            self.pt.be.wait(10).until(self.pt.be.ec.element_to_be_clickable(self.pt.be.button(ui_name=self.pt.el['button def_cancel']).xpath))
            time.sleep(0.5)
            self.__verifyStatus([True, True, True, True], self.pt.el['button def_start'])
            self.__verifyOutput()
        self.step.genStep("Verify user can traceroute data path ip")
        nexthop = applianceGet(RestURL.NEXTHOP)
        ip = nexthop[0]['nhop_ip']
        option = self.drive_data['traceroute_option'][1] % nexthop[0]['nhop_ifname']
        self.pt.be.inputbox(ui_name=self.pt.el['inputbox def_ip_hostname']).set(ip)
        self.pt.be.textarea(ui_name=self.pt.el['textarea def_options']).set(option)
        self.pt.be.button(ui_name=self.pt.el['button def_start'], ignore_hidden=True).click(1)
        self.pt.be.wait(10).until(self.pt.be.ec.element_to_be_clickable(self.pt.be.button(ui_name=self.pt.el['button def_cancel']).xpath))
        time.sleep(0.5)
        self.__verifyOutput()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

