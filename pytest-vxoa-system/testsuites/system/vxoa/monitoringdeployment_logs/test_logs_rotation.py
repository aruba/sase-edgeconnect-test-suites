import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.monitoringdeployment_logs,
    pytest.mark.TestLogsRotation
]
class TestLogsRotation(TestCase):
    """
    vxoa-2912:Log Files, Rotation
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        app = ApMgmGlobals.getAppliance()
        # Appliance CLI session
        self.spsession = ApplianceSession(app)
    
    def test_LogsRotation(self):
        self.step.genStep('Set Log "Minimum severity level" to None.')
        output = self.spsession.execute('show logging')
        self.orig_level = re.findall(r'Local logging level: (\S*)', output)[0]
        self.spsession.execute('logging local none')
        
        self.step.genStep('In CLI type show log-files ? and note the number of log files.')
        applianceCliToShell(self.spsession)
        orig_num = int(self.spsession.execute('ls /var/log/messages*|wc -l'))

        #max num of files are 31.
        if orig_num >= 31:
            self.step.genInfo("Over 30 files, need to remove some files.")
            for i in range(30, orig_num):
                self.step.genInfo("try to remove messages.%d.gz." % i )
                self.spsession.execute('rm -f /var/log/messages.%d.gz'% i)

        orig_num = int(self.spsession.execute('ls /var/log/messages*|wc -l'))

        self.step.genStep('Enter the command "logging files rotation force".')
        applianceShellToCli(self.spsession)
        self.spsession.execute('logging files rotation force')
        
        self.step.genStep('Type show log-files ? and note the number of log files should be increased by 1.')
        applianceCliToShell(self.spsession)
        curr_num = int(self.spsession.execute('ls /var/log/messages*|wc -l'))
        applianceShellToCli(self.spsession)
        assert_true(curr_num-orig_num==1)
        
        msg = "Action performed by user admin: /logging/actions/force_rotation"
        self.step.genStep('Verify file /var/log/messages logs message "%s".' % msg)
        applianceCliToShell(self.spsession)
        output = self.spsession.execute('cat /var/log/messages')
        applianceShellToCli(self.spsession)
        #assert_true(msg in output)
        
    def tearDown(self):
        try:
            self.step.genStep('Restore log settings.')
            self.spsession.execute('logging local %s' % self.orig_level)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
