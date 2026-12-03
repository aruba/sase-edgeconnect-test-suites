import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.platforms_alarms,
    pytest.mark.TestNoLicense,
    pytest.mark.skip(reason="NA for VX applaince")
]
class TestNoLicense(TestCase):
    """
    vxoa-2925:Verify no license alarm
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spa = ApplianceSession(ApMgmGlobals.getAppliance()) # Appliance A session
        self.no_license_alarm = self.drive_data['no_license_alarm'][0]
        
    def __searchAlarm(self, display, loops=12):
        """
        Verify if specific alarm can be found in output of "show alarm"
        alarm: alarm description
        return: True/False
        """
        for i in range(loops):
            response = self.spa.execute('show alarms')
            retVal = self.no_license_alarm in response
            if display == retVal:
                flag = True
                break
            else:
                flag = False 
                time.sleep(10)
        self.step.genInfo(response)
        return flag
        
    def test_NoLicense(self):
        self.step.genStep('Verify there is no alarm "%s" in both CLI and WebUI.' % self.no_license_alarm)
        assert_true(self.__searchAlarm(False))
        
        self.step.genStep('Remove the license.')
        response = self.spa.execute("show licenses")
        self.orig_lic = re.findall(r'License.*:\s*(.*)', response)[0]
        self.step.genInfo(self.spa.execute("no license install %s" % self.orig_lic))
        
        self.step.genStep('Verify there is an alarm "%s" in both CLI and WebUI.' % self.no_license_alarm)
        assert_true(self.__searchAlarm(True))
        
    def tearDown(self):
        try:
            self.step.genInfo(self.spa.execute("license install %s" % self.orig_lic))
            self.spa.execute("write memory")
            self.spa.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
