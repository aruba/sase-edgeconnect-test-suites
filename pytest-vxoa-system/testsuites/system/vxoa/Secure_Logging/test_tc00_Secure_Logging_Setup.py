import lab_credentials
import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc00_Secure_Logging_Setup
]
class Test_tc00_Secure_Logging_Setup(systemVxoaSecureLoggingTemp, TestCase):
    '''

    VXOA-63860: Test_tc00_Secure_Logging_Setup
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
        self.lanInterfaceName = "lan0"

        self.step.genInfo("===========================================================")
        self.step.genInfo("Get Appliance NEPK ID")
        self.step.genInfo("===========================================================")

        # self.mac = self.getMacAddress(self.interfaceName)
        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()
        self.gmsrest = GmsRest()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.step.genStep('Push labels')
        self.gmsrest.pushLabels()

        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.sps[0])
        mgmt_json_data['syslogd']['srcinf'] = self.lanInterfaceName
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.sps[0])
        #self.disable_vrf()

    def test_tc00_Secure_Logging_Setup(self):
        self.systemVxoaSecureLoggingTemp()
        self.configInterfaceLabel()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep('Sleep 15 seconds.')
        time.sleep(15)
        self.step.genStep('Remove ACL')
        self.configACL('disable')
        self.delete_segments()
        self.disable_vrf()
        self.setupHAWithDHCP()

