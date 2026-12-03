import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.platforms_alarms,
    pytest.mark.TestBoxBackwards
]
class TestBoxBackwards(TestCase):
    """
    vxoa-2928:Verify Box is in backwards alarm
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spa = ApplianceSession(ApMgmGlobals.getAppliance()) # Appliance A session
        self.box_backwards_alarm = self.drive_data['box_backwards_alarm'][0]
        self.interfaces = ['wan0', 'lan0']

        
    def __searchAlarm(self, display, loops=12):
        """
        Verify if specific alarm can be found in output of "show alarm"
        alarm: alarm description
        return: True/False
        """
        for i in range(loops):
            response = self.spa.execute('show alarms')
            retVal = self.box_backwards_alarm in response
            if display == retVal:
                flag = True
                break
            else:
                flag = False 
                time.sleep(10)
        self.step.genInfo(response)
        return flag
    
    def __getMacAddr(self):
        """
        Get mac addresses for wan0, lan0
        """
        mac = []
        for interface in self.interfaces:
            response = self.spa.execute("show interface %s brief" % interface)
            mac.append(re.findall(r'HW address:\s+(.*)', response)[0])
        return mac
    
    def __configInterfaces(self, mac):
        """
        Remove the configured mac addresses for wan0, lan0
        Configure wan0, lan0 with the assigned mac addresses
        Reboot and save changes for the appliance
        """
        for interface in self.interfaces:
            self.step.genInfo(self.spa.execute("no interface %s mac address" % interface))
        for i, interface in enumerate(self.interfaces):
            self.step.genInfo(self.spa.execute("interface %s mac address %s" % (interface, mac[i])))
        self.step.genInfo(self.spa.execute("reboot"))
        self.step.genInfo(self.spa.execute("yes"))
        assert_true(session.waitForAppliancesToReboot([self.spa]))
        self.spa.close()
        time.sleep(30)
        
    def test_BoxBackwards(self):
        self.step.genStep('Verify there is no alarm "%s" in CLI.' % self.box_backwards_alarm)
        assert_true(self.__searchAlarm(False))
        
        self.step.genStep('Swap the MAC addresses of lan0 and wan0, reboot.')
        self.orig_mac = self.__getMacAddr()
        self.__configInterfaces([self.orig_mac[1], self.orig_mac[0]])
        
        self.step.genStep('Verify there is an alarm "%s" in CLI.' % self.box_backwards_alarm)
        self.spa = ApplianceSession(ApMgmGlobals.getAppliance())

        if compareApplianceVersion(self.spa,"8.2.0"):
            self.step.genStep('start with version 8.2.0,there is no need to verify alarm.')
        else:
            assert_true(self.__searchAlarm(True))

    def tearDown(self):
        try:
            self.__configInterfaces(self.orig_mac)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spa.close()
