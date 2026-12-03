import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.monitoringdeployment_logs,
    pytest.mark.TestLogsSyslogToRemoteServer,
    pytest.mark.skip()
]
class TestLogsSyslogToRemoteServer(TestCase):
    """
    vxoa-2911:Syslog, log messages sent to remote server
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        app = ApMgmGlobals.getAppliance()
        # Appliance session
        self.spsession = ApplianceSession(app)
        self.beyond_9200 = compareApplianceVersion(self.spsession, (lab_credentials.get('ip_0412')))
        self.syslog_server = self.drive_data['syslog_server']
        self.receiver = self.drive_data['receiver']
        self.port_protocol = self.drive_data['port_protocol']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_para['testbed_type'] == "hardware":
            self.re_expression = self.drive_data['re_expression'][0] % (app['name'], self.syslog_server[0])
        else:
            self.re_expression = self.drive_data['re_expression'][0] % (app['name'].upper(), self.syslog_server[0])
        #VXOA - 62126 logging output does not display protocol & port information.
        if self.beyond_9200:
            self.cli_log_setting = self.drive_data['cli_log_setting'][0] % (self.receiver[0], self.receiver[1].lower(), self.receiver[2]+self.port_protocol[0])
        else:
            self.cli_log_setting = self.drive_data['cli_log_setting'][0] % (self.receiver[0], self.receiver[1].lower(), self.receiver[2])
        # Remote log receiver session
        self.syslog_session = session.Traffic_Generator({'mgmt_addr':self.syslog_server[0], 'login':self.syslog_server[1], 'password':self.syslog_server[2]})

    
    def test_LogsSyslogToRemoteServer(self):
        self.step.genStep('Delete all remote log receivers.')
        printCliError(self.spsession.execute("no logging %s" % self.syslog_server[0]))
        
        self.step.genStep('Clear /var/log/messages on syslog server at first.')
        self.syslog_session.execute('> /var/log/messages')
        
        self.step.genStep('Configure remote log receiver "%s" on appliance.' % self.receiver)
        printCliError(self.spsession.execute("logging %s facility %s" % (self.receiver[0], self.receiver[2])))
        printCliError(self.spsession.execute("logging %s trap %s" % (self.receiver[0], self.receiver[1])))
        printCliError(self.spsession.execute("logging %s trap override" % self.receiver[0]))
        
        self.step.genStep('Verify log messages are sent to the remote log receiver.')
        messages = self.syslog_session.execute('cat /var/log/messages')
        result = re.findall(self.re_expression, messages)
        self.step.genInfo('/var/log/messages: %s, result: %s.' % (messages, result))
        assert_true(result)
        
        self.step.genStep('Get output of "show logging" from CLI.')
        output = self.spsession.execute('show logging')
        self.step.genInfo(output)
        
        self.step.genStep('Verify log setting "%s" exists in CLI output.' % self.cli_log_setting)
        assert_true(self.cli_log_setting in output)
        
    def tearDown(self):
        try:
            self.step.genStep('Restore log settings.')
            printCliError(self.spsession.execute("no logging %s" % self.syslog_server[0]))
            
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
            self.syslog_session.close()
