import pytest
from api.common.apmgm_dependency import *
import datetime

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.packetcapture,
    pytest.mark.TestPacketCaptureCapture
]
class TestPacketCaptureCapture(unittest.TestCase):
    """
    Verify the function 'Packet Capture' works well.
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
           
    def test_PacketCaptureCapture(self):
        self.page = PacketCapture()
        ip = genIpAddr(qty=1)
        appliance = ApMgmGlobals.getAppliance()
        self.vxoa_name = "%s" % appliance['name'].upper()
        self.step.genInfo("VXOA_name: %s" % self.vxoa_name)

        self.step.genStep("Generate a package without sending packet to VXOA server")
        self.__genAndVerifyPackage(max_num=random.randint(1, int(self.drive_data['max_num'][0])), ip=ip, port=random.randint(1, 65535))
        self.step.genStep("Generate a package when send packet to VXOA server")
        tgs = createAllTgInfos()
        pinging(tgs[0], tgs[1])
        self.__genAndVerifyPackage(max_num=random.randint(1, 10), ip='', port='')
        pingAbort(tgs[0])
        clearAllTgInfos(tgs)

    def __genAndVerifyPackage(self, max_num=10000, ip=None, port=None):
        self.page.tb.delete()
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_max_num'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).set(max_num)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_ip'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).set(ip)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_port'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).set(port)
        self.page.be.button(ui_name=self.page.el['button def_start'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).click(10)
        assert_true(self.page.be.button(ui_name=self.page.el['button def_stop'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).is_enabled(), "Stop button is disabled after click Start button")
        assert_false(self.page.be.button(ui_name=self.page.el['button def_start'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).is_enabled(), "Start button is enabled after click Start button")
        assert_true(self.page.be.icon(attr=self.page.el['icon progress_bar']).is_displayed())
            
        self.page.be.button(ui_name=self.page.el['button def_stop'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).click(10)
        assert_false(self.page.be.button(ui_name=self.page.el['button def_stop'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).is_enabled(), "Stop button is enabled after click Stop button")
        assert_true(self.page.be.button(ui_name=self.page.el['button def_start'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).is_enabled(), "Start button is disable after click Stop button")

        self.step.genStep("Verify that a package is generated and its name is formatted to 'tcpdumps-VXOAName-yyyy-mm-dd-hh-mm-ss.tar.gz' ")
        file_name = self.page.tb.data(columns=[self.page.el['table hdr_file_name']])
        assert_equal(len(file_name), 1)
        file_name = file_name[0][0].upper().split(self.vxoa_name)
        self.step.genInfo('File name after split: %s' % file_name)
        assert_equal(len(file_name), 2)
        assert_equal(file_name[0], 'tcpdumps-'.upper())
        assert_true(datetime.datetime.strptime(file_name[1], '-%Y-%m-%d-%H-%M-%S.TAR.GZ'))
        

    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button def_stop'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).click(10)            
            self.page.tb.delete()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
