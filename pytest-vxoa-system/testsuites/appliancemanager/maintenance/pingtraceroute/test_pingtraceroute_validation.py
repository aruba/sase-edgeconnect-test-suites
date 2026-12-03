import pytest
from api.common.apmgm_dependency import *
import re,random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.pingtraceroute,
    pytest.mark.test_pingtraceroute_validation
]
class TestPingTracerouteValidation(unittest.TestCase):
    """
    Validation for ping/traceroute
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_PingTracerouteValidation(self):
        pt = PingTraceroute()
        msg_bar = pt.be.icon(attr=pt.be.el['common_element']['icon global_msg'])
        self.step.genStep("Input an invalid hostname and verify the output")
        pt.be.inputbox(ui_name=pt.el['inputbox def_ip_hostname']).set(genRandomChar(str_type='spec_char',length=8))
        assert_false(pt.be.button(ui_name=pt.el['button def_start'], ignore_hidden=True).is_enabled())
        assert_true(msg_bar.is_displayed())
        assert_equal(pt.el['text err_msg_invalid_host'], msg_bar.text)
        
        self.step.genStep("Clear hostname and verify the message")
        pt.be.inputbox(ui_name=pt.el['inputbox def_ip_hostname']).set('\ue007')
        assert_true(msg_bar.is_displayed())
        assert_equal(pt.el['text err_msg_no_ip'], msg_bar.text)
        assert_false(pt.be.button(ui_name=pt.el['button def_start'], ignore_hidden=True).is_enabled())
        
        self.step.genStep("Input an invalid option and verify the output")
        pt.be.inputbox(ui_name=pt.el['inputbox def_ip_hostname']).set(self.drive_data['ip_hostname'][0])
        pt.be.textarea(ui_name=pt.el['textarea def_options']).set('-' + random.choice('egjkouxyz'))
        pt.be.button(ui_name=pt.el['button def_start'], ignore_hidden=True).click(2)
        output = pt.be.textarea(ui_name=pt.el['textarea def_output']).value
        assert_true(pt.el['text err_msg_ping_invalid_option'] in output)
        
        self.step.genStep("Click 'Traceroute' button")
        pt.be.button(ui_name=pt.el['button def_traceroute']).click(1)
        
        self.step.genStep("Input an invalid hostname and verify the output")
        pt.be.inputbox(ui_name=pt.el['inputbox def_ip_hostname']).set(genRandomChar(str_type='spec_char',length=8))
        assert_false(pt.be.button(ui_name=pt.el['button def_start'], ignore_hidden=True).is_enabled())
        assert_true(msg_bar.is_displayed())
        assert_equal(pt.el['text err_msg_invalid_host'], msg_bar.text)
        
        self.step.genStep("Clear hostname and verify the message")
        pt.be.inputbox(ui_name=pt.el['inputbox def_ip_hostname']).set('\ue007')
        assert_true(msg_bar.is_displayed())
        assert_equal(pt.el['text err_msg_no_ip'], msg_bar.text)
        assert_false(pt.be.button(ui_name=pt.el['button def_start'], ignore_hidden=True).is_enabled())
        
        self.step.genStep("Input an invalid option and verify the output")
        pt.be.inputbox(ui_name=pt.el['inputbox def_ip_hostname']).set(self.drive_data['ip_hostname'][0])
        pt.be.textarea(ui_name=pt.el['textarea def_options']).set('-' + random.choice('abcejkouvxy'))
        pt.be.button(ui_name=pt.el['button def_start'], ignore_hidden=True).click(2)
        output = pt.be.textarea(ui_name=pt.el['textarea def_output']).value
        assert_true(pt.el['text err_msg_route_invalid_option'] in output)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
