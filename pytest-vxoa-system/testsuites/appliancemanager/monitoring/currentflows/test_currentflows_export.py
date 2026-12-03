import pytest
from api.common.apmgm_dependency import *
import csv,io

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.test_currentflows_export,
    pytest.mark.skip()
]
class TestCurrentFlowsExport(unittest.TestCase):
    """
    Verify the 'Export' function can work well in Flows page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.cf = CurrentFlows()

    def test_currentfolwsExport(self):
        self.step.genStep("Generate a flow")
        self.tgnfos = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgnfos[1], self.tgnfos[0], ['21'],'tcp')

        el_section = self.cf.be.icon(attr=self.cf.el['icon el_section']).xpath
        self.cf.be.button(ui_name=self.cf.el['button refresh'], section=el_section).click(3)

        self.step.genStep("Verify one flow are shown")
        assert_true(self.cf.verifyCurrFlowsCount(expected =1))

        self.step.genStep("Delete the download files")
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        self.ls_downloads = 'ls ~/Downloads/*.csv'
        self.rm_downloads = 'rm -rf ~/Downloads/*.csv'
        self.sel_session.execute(self.rm_downloads)

        self.step.genStep("Click the button 'Export'")
        self.cf.be.button(ui_name=self.cf.el['button export'], section=el_section).click(20)
        files = self.sel_session.execute(self.ls_downloads).split()

        self.cat_downloads = 'cat ~/Downloads/*.csv'
        self.content = [row for row in csv.reader(io.StringIO(self.sel_session.execute(self.cat_downloads)))]
        self.step.genInfo('The file content=====%s' %self.content)

        self.step.genStep('Verify a csv file is downloaded and the file name is correct.')
        act_fname = os.path.basename(files[0])
        exp_fname = self.drive_data["export_file_name"][0]
        self.step.genInfo('Exp name: %s, Act name: %s.' % (exp_fname, act_fname))
        assert_equal(exp_fname, act_fname)

        self.step.genStep("Verify the header.")
        exp_header = self.drive_data["export_table_header"]
        act_header = self.content[0]
        act_header = [myL.strip () for myL in act_header]
        assert_equal(exp_header, act_header)

        self.step.genStep("Verify the content.")
        for i in self.content:
            if i[3]=='Ftp':
                act_content = i
        self.step.genInfo('act content=====%s' %act_content)

        rest_flow_data = applianceGet(RestURL.FLOWS)['flows']
        self.step.genInfo('rest_flow_data=====%s' %rest_flow_data)
        for j in rest_flow_data:
            if j[3] == 'Ftp':
                exp_content = j
        self.step.genInfo('Exp content=====%s' %exp_content)

        len_content = len(act_content)
        self.step.genInfo('len_content=====%s' %len_content)
        for i in range(0,len_content-1):
            if i in (20,21,22,23,25):
                self.step.genInfo('EXP %s ===== %s' % (exp_header[i],exp_content[i]))
                self.step.genInfo('ACT %s ===== %s' % (act_header[i],act_content[i]))
                assert_true(float(exp_content[i]) >= float(act_content[i]))
            elif i in (19,24):
                pass
            else:
                self.step.genInfo('EXP %s ===== %s' % (exp_header[i],exp_content[i]))
                self.step.genInfo('ACT %s ===== %s' % (act_header[i],act_content[i]))
                assert_equal(str(act_content[i]),str(exp_content[i]))

    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tgnfos[0],self.tgnfos[1])
            clearAllTgInfos(self.tgnfos)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
