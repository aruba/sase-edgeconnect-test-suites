import pytest
from api.common.apmgm_dependency import *
import datetime
import session

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.packetcapture,
    pytest.mark.TestPacketCaptureDownload
]
class TestPacketCaptureDownload(unittest.TestCase):
    """
    Verify the function Download works well.
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sel_session = session.Traffic_Generator(ApMgmGlobals.getSelServer())
        self.rm_downloads = 'rm -rf ~/Downloads/tcpdumps*.tar.gz' 
        self.ls_downloads = 'ls ~/Downloads/tcpdumps*.tar.gz' 
           
    def test_PacketCaptureDownload(self):
        self.page = PacketCapture()
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_start']).click(10)
        self.page.be.button(ui_name=self.page.el['button def_stop']).click()
        self.page.be.wait(10).until_not(self.page.be.ec.element_to_be_clickable(self.page.be.button(ui_name=self.page.el['button def_stop']).xpath))
        
        self.step.genStep("Verify the Download button is disabled when no data of table is selected")
        assert_false(self.page.be.button(ui_name=self.page.el['button def_download']).is_enabled())
        exp_fname = self.page.tb.data(columns=[self.page.el['table hdr_file_name']])
        self.step.genStep("Verify the Download button is enabled when data of table is selected")
        self.page.tb.select(row=1)
        assert_true(self.page.be.button(ui_name=self.page.el['button def_download']).is_enabled())
        
        self.step.genStep("Verify the file is download successfully when one row of the table is selected")
        self.sel_session.execute(self.rm_downloads)
        self.page.be.button(ui_name=self.page.el['button def_download']).click(10)
        files = self.sel_session.execute(self.ls_downloads).split()
        self.step.genInfo('files downloaded: %s' % files)
        #verify the file is download successfully 
        act_fname = os.path.basename(files[0])
        self.step.genInfo('Exp name: %s, Act name: %s.' % (exp_fname[0][0], act_fname))
        assert_equal(exp_fname[0][0], act_fname)

        #Verify Download is successfully when multi-files are seleted
        self.page.be.button(ui_name=self.page.el['button def_start']).click(10)
        self.page.be.button(ui_name=self.page.el['button def_stop']).click()
        self.page.be.wait(10).until_not(self.page.be.ec.element_to_be_clickable(self.page.be.button(ui_name=self.page.el['button def_stop']).xpath))

        exp_fname = self.page.tb.data(columns=[self.page.el['table hdr_file_name']])
        self.step.genStep("Verify the files are download successfully when two rows of the table are selected")
        self.page.tb.select(row=[1,2])
        self.sel_session.execute(self.rm_downloads)
        self.page.be.button(ui_name=self.page.el['button def_download']).click(10)
        files = self.sel_session.execute(self.ls_downloads).split()
        self.step.genInfo('files downloaded: %s' % files)
        #verify the file is download successfully 
        act_fname = [[os.path.basename(files[0])],[os.path.basename(files[1])]]
        self.step.genInfo('Exp name: %s, Act name: %s.' % (exp_fname, act_fname))
        assert_equal(sorted(exp_fname), sorted(act_fname))
        self.step.genStep("Verify the Download button is disabled after delete all the data of table")
        self.page.tb.delete()
        time.sleep(3)
        assert_false(self.page.be.button(ui_name=self.page.el['button def_download']).is_enabled())
        
    def tearDown(self):
        try:
            self.page.tb.delete()
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
