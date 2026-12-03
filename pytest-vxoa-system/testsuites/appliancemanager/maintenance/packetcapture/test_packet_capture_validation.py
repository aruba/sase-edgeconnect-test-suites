import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.packetcapture,
    pytest.mark.TestPacketCaptureValidation
]
class TestPacketCaptureValidation(unittest.TestCase):
    """
    Validation test for Packet Capture setting.
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
    
    def test_PacketCaptureValidation(self):
        self.page = PacketCapture()
        self.step.genStep('Verify validation of %s' % self.page.el['inputbox def_max_num'])
        invalid_val = negValue(valid_type="number", valid_range=[0,int(self.drive_data['max_num'][0])])
        invalid_val.append(0)
        for val in invalid_val:
            self.step.genInfo("Verify that err msg is display when set '%s' to %s" % (self.page.el['inputbox def_max_num'], val))
            self.page.be.inputbox(ui_name=self.page.el['inputbox def_max_num'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).set(val)
            if isinstance(val, int) and val > 100000000:
                assert_true(self.page.be.text(ui_name=self.page.el['text err_msg_max_num_larger']).is_displayed())
                continue
            if val == '\ue003':
                assert_true(self.page.be.text(ui_name=self.page.el['text err_msg_max_num_empty']).is_displayed())
                continue
            if isinstance(val, int) and val == 0:
                assert_true(self.page.be.text(ui_name=self.page.el['text err_msg_max_num_smaller']).is_displayed())
                continue
            assert_true(self.page.be.text(ui_name=self.page.el['text err_msg_max_num']).is_displayed())
            assert_false(self.page.be.button(ui_name=self.page.el['button def_start']).is_enabled())

        self.page.be.inputbox(ui_name=self.page.el['inputbox def_max_num'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).set(self.drive_data['max_num_default'][0])
        self.step.genStep('Verify validation of %s' % self.page.el['inputbox def_ip'])
        invalid_val = negValue(valid_type="number", valid_range=[0,255], allow_null=True)
        ip = genIpAddr()[0].split('.')
        neg_ip = [ip[0]]
        for i, val in enumerate(ip):
            if i==0:
                continue
            neg_ip.append(neg_ip[i-1] + '.' + val)
        neg_ip[3] = neg_ip[3] + '.' + ip[1]
        neg_ip.extend(invalid_val)
        self.validation(ui_name=self.page.el['inputbox def_ip'], err_msg=self.page.el['text err_msg_ip'], invalid_val=neg_ip)

        self.page.be.inputbox(ui_name=self.page.el['inputbox def_ip'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).set('')
        self.step.genStep('Verify validation of %s' % self.page.el['inputbox def_port'])
        invalid_val = negValue(valid_type="number", valid_range=[1,65535], allow_null=True)
        self.validation(ui_name=self.page.el['inputbox def_port'], err_msg=self.page.el['text err_msg_port'], invalid_val=invalid_val)
     
    def validation(self, ui_name=None, err_msg=None, invalid_val=None):
        for val in invalid_val:
            self.step.genInfo("Verify that err msg '%s' is display when set '%s' to %s" % (err_msg, ui_name, val))
            self.page.be.inputbox(ui_name=ui_name, section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).set(val)
            assert_true(self.page.be.text(ui_name=err_msg).is_displayed())
            assert_false(self.page.be.button(ui_name=self.page.el['button def_start']).is_enabled())
               
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
