import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import appliancehelper


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_upgrade_from_vxoa816_to_latest_verify_tcpmss,
    pytest.mark.skip()
]
class TestTcpmssUpgradeFromVxoa816ToLatestVerifyTcpmss(SystemVxoaMaxTCPMSSTemp, TestCase):
    """
    VXOA-32005
    Upgrade from VXOA 8.1.6 to test version, verify Max TCP MSS.
    author: lyang
    """

    def init(self):
        if not self.beyond817:
            return
        self.orig_version = getApplianceVersion(self.spsessions[0], 'full')
        logging.info('Appliance orig full version is: ' + self.orig_version)

        self.tb = GmsTestGlobals.getTestbed().name
        self.specified_version = None

        if "VXOA_BRANCH" in os.environ:
            self.final_version = os.environ["VXOA_BRANCH"]
            if self.final_version in self.orig_version:
                self.final_version = self.orig_version
        else:
            self.final_version = self.orig_version

        self.test_version = (lab_credentials.get('ip_0329') + '_67090')
        self.empty_db = 1
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "800"
        self.traffic_port = [self.drive_data['port'][0]]
        self.tcp_mss_should_match = True

    def after(self):
        orig_version_installed = self.checkVxoaVersionOnAppliances(self.orig_version)
        if not orig_version_installed:
            self.empty_db = 0
            self.upgradeToOrigVersion()

    def test_tcpmss_upgrade_from_vxoa816_to_latest_verify_tcpmss(self):
        if not self.beyond817:
            return
        self.empty_db = 1
        self.upgradeToTestVersion()
        self.empty_db = 0
        self.upgradeToHigherVersion()
        self.SystemVxoaMaxTCPMSSTemp()