import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test17_firewall_modes
]
class Test17firewallmodes(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Firewall Mode test.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test17_firewall_modes(self):
        self.sps_name = ['ecve1']
        self.tgs_name = ['TGE1', 'TGB3']
        self.init()
        self.step.genStep('Firewall Mode test')
        self.verify_firewall_mode()

    def tearDown(self):
       pass