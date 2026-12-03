import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.packetcapture,
    pytest.mark.TestPacketCaptureFileSize
]
class TestPacketCaptureFileSize(unittest.TestCase):
    """
    Verify that the text next to Inputbox 'Maximum Number of Packets' is updated correctly.
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
    
    def test_PacketCaptureFileSize(self):
        self.page = PacketCapture()
        for i in range(3):
            num = random.randint(1, int(self.drive_data['max_num'][0]))
            self.page.be.inputbox(ui_name=self.page.el['inputbox def_max_num'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).set(num)
            self.step.genStep('Verify that the file size in the text next to inputbox %s is updated correctly when %s is set to %s' % (self.page.el['inputbox def_max_num'], self.page.el['inputbox def_max_num'], num))
            #reserve two decimal fractions in scientific notation 
            #assert_true(self.page.be.text(ui_name='Estimated size per packet capture file is %.2eMB' % self.drive_data['packet_size'][0]*num).is_displayed())
            assert_true(self.page.be.text(ui_name=self.page.el['text file_size'] % round(float(self.drive_data['packet_size'][0])*num,2)).is_displayed())
               
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
