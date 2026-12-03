import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test11_logging_on_remote_syslog_server
]
class Test11loggingonremotesyslogserver(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Features:Remote Log server
    Description: verify log on TGA2 from ECVA2, Syslog server running on ECVA2

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test11_logging_on_remote_syslog_server(self):
        self.sps_name = ['ecva2']
        self.tgs_name = ['TGA2']
        self.init()
        self.step.genStep('verify log on TGA2 from ECVA2')
        self.verify_log_remote_syslog_server(session=self.tgs[0]['tgsess'], sp=self.sps[0])

    def tearDown(self):
       pass