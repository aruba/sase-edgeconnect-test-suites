import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test13_appliance_regioons
]
class Test13applianceregioons(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Verify  Regions  after upgrade

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test13_appliance_regioons(self):
        self.appliance_regioons = [['eupval-ecva1', 'Bangalore'], ['eupval-ecva2', 'Bangalore'],
                                   ['eupval-ecvb1', 'Delhi'],
                                   ['eupval-ecvb2', 'Delhi'], ['eupval-ecvc1', 'Mumbai'], ['eupval-ecvc2', 'Mumbai'],
                                   ['eupval-ecvd1', 'Brazil'], ['eupval-ecve1', 'US']]
        self.init()
        self.step.genStep('Verify  Regions  after upgrade')
        self.verify_appliance_regioons(appliance_regioons=self.appliance_regioons)
    def tearDown(self):
       pass