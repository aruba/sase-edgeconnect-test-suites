import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.platforms_alarms,
    pytest.mark.TestTunnelDown
]
class TestTunnelDown(TestCase):
    """
    vxoa-2924:Verify tunnel down alarm
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tdown_alarm = self.drive_data['tdown_alarm'][0]
        self.ui_alarm = self.drive_data['ui_alarm']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        resetTunnel(self.spsessions, self.sps)
        self.tunnel_name = getTunnelInfo(self.spsessions[1])['name']
    
    def __tunnelDown(self, down=True):
        """
        Set tunnel up/down.
        """
        self.spsessions[1].execute('interface tunnel %s admin %s' % (self.tunnel_name, 'down' if down else 'up'))
    
    def __searchAlarm(self, alarm):
        """
        Verify specific alarm returned by command "show alarms" is shown.
        alarm: alarm description
        return: a list, if alarm can be found, return the alarm description, if not found, return a null list
        """
        for i in range(6):
            response = self.spsessions[0].execute('show alarms')
            retVal = re.findall(r'%s' % alarm, response)
            if retVal: break
            else: time.sleep(10)
        self.step.genInfo(response)
        return retVal
        
    def test_TunnelDown(self):
        self.step.genStep('Verify there is no alarm "%s" in both CLI and WebUI.' % self.tdown_alarm)
        assert_false(self.__searchAlarm(self.tdown_alarm))
        
        self.step.genStep('On appliance B, set tunnel as down.')
        self.__tunnelDown(True)
        
        self.step.genStep('Verify there is an alarm "%s" in both CLI and WebUI.' % self.tdown_alarm)
        assert_true(self.__searchAlarm(self.tdown_alarm))
        
    def tearDown(self):
        try:
            self.__tunnelDown(False)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
            time.sleep(15)
