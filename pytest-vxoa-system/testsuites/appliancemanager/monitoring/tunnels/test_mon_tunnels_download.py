import pytest
from api.common.apmgm_dependency import *
import csv,io

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.mon_tunnels,
    pytest.mark.test_mon_tunnels_download
]
class TestMonTunnelsDownload(unittest.TestCase):
    """
    sel-651:Verify the 'Download Data' function
    author: tjiaen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = MonTunnels()
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
    
    def test_monTunnelsDownload(self):
        self.step.genStep('Clear the .csv files in folder')
        self.sel_session.execute('rm -rf ~/Downloads/*.csv')
        self.step.genStep('Download the file')
        rest = applianceGet(RestURL.TUNNELS_FLOW)
        self.page.be.button(ui_name=self.page.el['button def_download']).click(20)
        self.step.genStep('Verify the file is downloaded to server.')
        files = self.sel_session.execute('ls ~/Downloads/').split()
        self.file_name = self.drive_data['file_name'][0]       
        assert_true(self.file_name in files)
        self.step.genStep('Verify the file content is consistent with the REST')
        df = [row for row in csv.reader(io.StringIO(self.sel_session.execute('cat ~/Downloads/'+self.file_name)))]
        self.step.genInfo("Download file: %s" % df)
        for i in rest:
            minTime = time.strftime("%a %b %d %Y %H:%M:%S", time.localtime(float(str(rest[i]["minTime"])[0:10]))) + time.strftime(" GMT%z (%Z)")
            maxTime = time.strftime("%a %b %d %Y %H:%M:%S", time.localtime(float(str(rest[i]["maxTime"])[0:10]))) + time.strftime(" GMT%z (%Z)")
            line = [i,
                    repr(rest[i]["lrx"]),
                    repr(rest[i]["wtx"]),
                    repr(rest[i]["wrx"]),
                    repr(rest[i]["ltx"]),
                    repr(rest[i]["tcpFlowCount"]),
                    repr(rest[i]["tcpAccFlowCount"]),
                    repr(rest[i]["nonTcpFlowCount"]),
                    repr(rest[i]["preLossPktCount"]),
                    repr(rest[i]["postLossPktCount"]),
                    repr(rest[i]["preOOOPktCount"]),
                    repr(rest[i]["postOOOPktCount"]),
                    repr(rest[i]["wrxPkts"]),
                    repr(rest[i]["latency"]),
                    minTime,
                    maxTime,
                    '']
            self.step.genInfo("tunnel entry: %s" % line)
            assert_true(line in df)
        
    def tearDown(self):
        try:
            self.step.genStep('Delete file')
            self.sel_session.execute('rm ~/Downloads/%s' % self.file_name)
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
