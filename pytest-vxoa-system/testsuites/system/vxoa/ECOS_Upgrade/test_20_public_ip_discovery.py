import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test20_public_ip_discovery
]
class Test20publicipdiscovery(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Public IP Discovery on Ecva1.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test20_public_ip_discovery(self):
        self.sps_name = ['ecva1']
        self.init()
        self.step.genStep('Public IP Discovery on Ecva1 ')
        out_rest = applianceGetBySp(RestURL.NETWORK_INTERFACES, self.sps[0])
        flag = False
        for interface in out_rest["ifInfo"]:
            if interface['ifname'] == "wan2" and interface['publicIp'] != "":
                self.step.genStep('wan2 -> %s' % interface['publicIp'])
                flag = True
                break
        assert_true(flag, 'no public ip discovered')
        try:
            logging.info("Verify tunnel to_eupval-ecvb1_INET1-INET1 is up after Public IP Discovery .")
            state = self.allspsessions[0].execute("show interfaces tunnel to_eupval-ecvc1_INET1-INET1 summary")
            assert_true("Up - " in state)
        except Exception:
            raise

    def tearDown(self):
       pass