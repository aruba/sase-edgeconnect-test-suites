import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test43_VXOA_63667,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test43_VXOA_63667(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: VXOA-63667: Add support for device only static routes


    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version = os.environ['VXOA_BRANCH']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.vrs_name = []
        self.sps_name = []
        self.tgs_name = []
  

    def test43_VXOA_63667(self):
        self.sps_name = ['ecvd1']
        self.vrs_name = ['VR7','VR6']
        self.pppoe_id = 0
        self.pppoe_name = 'ppp0'
        self.pppoe_if = 'wan0'
        self.pppoe_rtr = 'rtr4'
        self.init()
        self.spsessions = [ApplianceSession(x) for x in self.sps]


        self.step.genStep('Check if the vti interfaceid is included under interface selection of static routes. ')
        result = applianceGetBySp(RestURL.NETWORK_ROUTES, self.sps[0])
        assert_true(result["mgmt"][-1]['ifname'] == "vti10")


        self.step.genStep("Add a static route and select vti/pppoe interface for outgoing traffic. Verify whether the configured route with pppoe interface is added accordingly and The route should be saved without adding the next hop address")
        result = applianceGetBySp(RestURL.NETWORK_ROUTES, self.sps[0])
        assert_true(result["mgmt"][-1]['prefix'] == (lab_credentials.get('ip_2935') + "/32"))
        assert_true(result["mgmt"][-1]['ifname'] == "vti10")


        self.step.genStep('Check if the PPPoe interfaceid is included under interface selection of static routes. ')
        result = applianceGetBySp(RestURL.NETWORK_ROUTES, self.sps[0])
        assert_true (result["mgmt"][-4]['ifname'] == self.pppoe_name)
        assert_true(result["mgmt"][-3]['ifname'] == self.pppoe_name)

        self.step.genStep("Add a static route and select pppoe interface for outgoing traffic. Verify whether the configured route with pppoe interface is added accordingly and The route should be saved without adding the next hop address")
        result = applianceGetBySp(RestURL.NETWORK_ROUTES, self.sps[0])
        assert_true (result["mgmt"][-2]['prefix'] == (lab_credentials.get('ip_1239') + "/24"))
        assert_true(result["mgmt"][-2]['ifname'] == self.pppoe_name)



    def tearDown(self):
        pass
