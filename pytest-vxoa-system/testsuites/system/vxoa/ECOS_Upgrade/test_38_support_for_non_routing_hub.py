import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']
pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test38_support_for_non_routing_hub,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0402') + "_00000"), reason='Test disabled for this version')
]
class test38Supportfornonroutinghub(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: Support for Non-routing Hub (Stub Hub), ecvc2 hub routing as do not re-advertise routes (stub hub).
    Ecvd1 - spoke where we check subnet routes as below ['<redacted-ip>/24', '<redacted-ip>/24'],
    from ECVC2 (NR stub Hub routing configured as do not re-advertise routes (stub hub) which has ['<redacted-ip>/24', '<redacted-ip>/24']),
    and ['<redacted-ip>/24', '<redacted-ip>/24'] from ECVE1(routing hub which has)
    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test38_support_for_non_routing_hub(self):
        self.sps_name = ['ecvd1']
        self.init()
        self.step.genInfo("Support for Non-routing Hub (Stub Hub)-ecvc2")
        self.verify_subnets_are_shared_from_stub_Hub()
        self.step.genInfo("Support for Hub ecve1")
        self.verify_subnets_are_shared_from_Hub()

    def verify_subnets_are_shared_from_stub_Hub(self):
        routes = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[0])['subnets']['entries']
        routes_match = [(lab_credentials.get('ip_1999') + '/24'), (lab_credentials.get('ip_1997') + '/24')]
        flag = 0
        for entry in routes:
            if entry['state']['prefix'] == routes_match[flag] and entry['state']['learnFrom']=='LRN_SPS_NRHUB':
                logger.info(entry)
                flag += 1
                if flag == 2: break
            continue
        assert_true(flag == 2, "2 subnet from no routing hub routes not found")

    def verify_subnets_are_shared_from_Hub(self):
        routes = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[0])['subnets']['entries']
        routes_match = [(lab_credentials.get('ip_2004') + '/24'), (lab_credentials.get('ip_2003') + '/24')]
        flag = 0
        for entry in routes:
            if entry['state']['prefix'] == routes_match[flag] and entry['state']['learnFrom']=='LRN_SPS_HUB':
                logger.info(entry)
                flag += 1
                if flag == 2: break
            continue
        assert_true(flag == 2, "2 subnet from no routing hub not found")


    def tearDown(self):
       pass