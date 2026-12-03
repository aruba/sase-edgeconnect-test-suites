import lab_credentials
import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc99_Secure_Logging_Teardown
]
class Test_tc99_Secure_Logging_Teardown(systemVxoaSecureLoggingTemp, TestCase):
    '''

    VXOA-63869: Test_tc99_Secure_Logging_Setup
    author: <redacted>
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    '''

    def init(self):
        assert_true(self.beyond9200, "Feature not supported in this version, exiting")
        assert_true(self.gms_beyond_9200, "Feature not supported in this version, exiting")

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_names = ['a', 'b', 'c', 'd']
        self.sps = []
        for sp in self.sp_names:
            self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
       
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.gms_beyond_9200 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.2.0')
        self.init()

        self.step.genInfo("===========================================================")
        self.step.genInfo("Get Appliance NEPK ID")
        self.step.genInfo("===========================================================")

        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()
        self.vlan_id = 10


    def test_tc99_Secure_Logging_Teardown(self):
        self.systemVxoaSecureLoggingTemp()
        try:
            self.step.genStep("Restore settings.")
            self.restore()
            self.tgs[0]['tgsess'].execute("ip link del eth1.%s" % self.vlan_id)
            self.step.genStep('Remove applied overlay.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep('Sleep 15 seconds.')
            time.sleep(15)
            self.step.genStep('Remove ACL')
            self.configACL('disable')
            self.delete_segments()
            self.disable_vrf()
            self.setupHAWithDHCP()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

