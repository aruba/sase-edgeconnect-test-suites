import pytest
import time

from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.monitoringdeployment_logs,
    pytest.mark.TestLogsEventsLogging
]
class TestLogsEventsLogging(TestCase):
    """
    vxoa-2913:Events logging, Alert
    vxoa-3011:Events logging, Debug, Info, Notice
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        app = ApMgmGlobals.getAppliance()
        # Appliance CLI session
        self.spsession = ApplianceSession(app)
        self.beyond817 = compareApplianceVersion(self.spsession, "8.1.7")
    
    def test_LogsEventsLogging(self):
        self.step.genStep('Record the original "Minimum severity level".')
        output = self.spsession.execute('show logging')
        self.step.genInfo(output)
        self.orig_level = re.findall(r'Local logging level: (\S*)', output)[0]
        
        for sev in ['debug', 'info', 'notice']:
            self.step.genStep('Set Log "Minimum severity level" to %s.' % sev)
            applianceCliToShell(self.spsession)
            self.spsession.execute('> /var/log/messages')
            applianceShellToCli(self.spsession)
            self.step.genInfo(self.spsession.execute('logging local %s' % sev) )
            applianceCliToShell(self.spsession)
            self.step.genStep('Verify corresponding level logs are displayed.')
            time.sleep(20)
            output = self.spsession.execute('cat /var/log/messages|grep "mgmtd.%s"' % sev.upper())
            assert_true(output)
        
        self.step.genStep('Set "Minimum severity level" to info and verify alarms are logged to /var/log/messages.')
        applianceShellToCli(self.spsession)
        self.step.genInfo(self.spsession.execute('logging local info') )
        applianceCliToShell(self.spsession)
        
        for sev in ['critical', 'major', 'minor', 'warning']:
            alarm_id = self.drive_data[sev][0]
            if self.beyond817:
                alarm_raise_msg = self.drive_data[sev][3]
                alarm_clear_msg = self.drive_data[sev][4]
            else:
                alarm_raise_msg = self.drive_data[sev][1]
                alarm_clear_msg = self.drive_data[sev][2]

            self.spsession.execute('> /var/log/messages')
            self.step.genStep('Generate a %s alarm, id: %s.' % (sev, alarm_id))
            restRaiseAppAlarm(alarm_id)
            self.step.genStep('Verify "ALARM RAISE" message is logged.')
            time.sleep(20)
            output = self.spsession.execute('cat /var/log/messages')
            msg = re.findall(alarm_raise_msg, output)
            self.step.genInfo(msg)
            assert_true(msg)
            self.step.genStep('Clear the alarm.')
            restClearAppAlarm(alarm_id)
            self.step.genStep('Verify "ALARM CLEAR" message is logged.')
            time.sleep(20)
            output = self.spsession.execute('cat /var/log/messages')
            msg = re.findall(alarm_clear_msg, output)
            self.step.genInfo(msg)
            assert_true(msg)
            
    def tearDown(self):
        try:
            self.step.genStep('Restore log settings.')
            applianceShellToCli(self.spsession)
            self.step.genInfo(self.spsession.execute('logging local %s' % self.orig_level))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
