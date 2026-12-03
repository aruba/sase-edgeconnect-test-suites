import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']
pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test37_IDS_status,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0402') + "_00000"), reason='Test disabled for this version')
]
class test37IDSstatus(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the IDS State.
    author: Jkumar
    Description Features: IDS state.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test37_IDS_status(self):
        self.sps_name = ['ecva2']
        self.init()
        self.step.genInfo("Verify IDS state")
        self.verify_ids_ips_state(sps=self.sps[0]['name'],mode='ids')

    def verify_ids_ips_state(self, sps=None, mode="ids"):
        """
        It will check if given list of sps are in given IDS/IPS state (mode)
        """
        self.step.genStep("Verify IDS/IPS State on Appliance(s)")
        ids_state = getGmsRestSession(GmsRestURL.IDS_STATE)
        logger.info("IDS/IPS state: %s" % ids_state)
        if not ids_state and mode == "disabled":
            logger.info("Appliances are in disabled mode as expected")
            return
        for sp in [sps]:
            appliance_id = str(self.getApplianceID(sp))
            logging.info("Appliance: %s; App ID/nePk: %s" % (sp, appliance_id))
            if appliance_id in ids_state[mode]:
                logging.info("Appliance %s is in mode %s, as expected" % (sp, mode))
            else:
                assert_true(False, "Appliance %s is not in expected IDS/IPS state" % sp)


    def tearDown(self):
       pass