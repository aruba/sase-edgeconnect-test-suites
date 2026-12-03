import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']
pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test36_shaper_max_bandwidth_for_edgeha,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0402') + "_00000"), reason='Test disabled for this version')
]
class test36ShaperMaxbandwidthforedgeha(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Shaper Max Bandwidth for EdgeHA after upgrade.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test36_shaper_max_bandwidth_for_edgeha(self):
        self.sps_name = ['ecvb1','ecvb2']
        self.init()
        self.step.genInfo("Shaper Max Bandwidth for EdgeHA")
        # inbound_shaper = """inbound wan shaper
        #   Max Rate(cfg/dyn) : 28000 / Disabled  kbps"""
        #inbound_shaper =r"\r\ninbound\swan\sshaper\r\n\s+Max\sRate(cfg/dyn)\s:\s28000"
        inbound_shaper = "\s+Max\sRate\(cfg/dyn\)\s:\s28000"

        state = self.allspsessions[0].execute("show shaper")
        state1 = self.allspsessions[1].execute("show shaper")
        assert_true(len(re.findall(inbound_shaper, state))==2, "inbound shaper max ha not found")
        assert_true(len(re.findall(inbound_shaper, state1)) == 2, "inbound shaper max ha not found")


    def tearDown(self):
       pass