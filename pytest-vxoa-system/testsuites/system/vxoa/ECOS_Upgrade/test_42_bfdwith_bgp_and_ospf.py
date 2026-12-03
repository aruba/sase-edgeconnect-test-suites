import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test42_bfdwith_bgp_and_ospf,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_2_10_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0419') + "_95007"), reason='Test disabled for this version')
]
class test42_bfdwith_bgp_and_ospf(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: BiDirectional Forwarding Detection (BFD)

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
        self.segment_id = self.drive_data['segment_id']

    def test42_bfdwith_bgp_and_ospf(self):
        self.sps_name = ['ecva2','ecvd1']
        self.vrs_name = ['vr3', 'vr7']
        self.vr3_g1 = (lab_credentials.get('ip_1903'))
        self.vr7_g1 = (lab_credentials.get('ip_2002'))
        self.init()

        self.step.genStep('Verify BFD state should be up in ecva2')
        self.verify_bfd_state(self.sps[0], segment="Default", local_ip=self.tb_params['ECVA2-LAN2'], \
                              remote_ip=self.vr3_g1, \
                              local_intf='any', state="Up")

        self.step.genStep('Verify BFD state should be up in ecvd1')
        self.verify_bfd_state(self.sps[1], segment="blue", local_ip=self.tb_params["ECVD1-LAN0"], \
                                 remote_ip=self.vr7_g1, \
                            local_intf='lan0', state="Up")



    def tearDown(self):
        pass
