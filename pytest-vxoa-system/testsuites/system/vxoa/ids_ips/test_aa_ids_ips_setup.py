import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_aa_ids_ips_setup,
    pytest.mark.systemtest_ids_ips_inline_mini_reg
]
class TestAAIdsIpsSetup(SystemVxoaIDSIPSTemp, TestCase):
    """
    Setup base config for IDS/IPS testcases.
    VXOA-XXXXX Testcase to setup base config for IDS/IPS testcases 
    author: lab_user
    Steps:
      1. Add labels to interfaces
      2. Enable segmentation
      3. Assign Advanced Security Standard license
      4. Enable "IDS" mode on appliances
      5. Verify that actually "IDS" mode is enabled on appliances
      6. Check eligibility of appliances for "IDS/IPS"
      7. Display suricata engine version
      8. Create BIO
      9. Apply the BIO
     10. Verify that expected number of tunnels are created
    """

    def init(self):
        #self.tCli = TunnelsCli()
        pass

    def test_aa_ids_ips_setup(self):
        self.addLabels()
        self.enable_vrf()
        self.assign_adv_sec_license(license_type="adv_sec_standard")
        self.apply_ids_ips(mode='ids')
        self.verify_ids_ips_state(mode='ids')
        self.check_ids_ips_eligibility()
        self.check_suricata_engine_version()
        self.createBIO()
        self.applyBIO()
        self.step.genStep("Verify expected number of tunnels are created")
        self.verifyTunnelsUpCount(self.spsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10,
                                   passthroughinclude=False)
