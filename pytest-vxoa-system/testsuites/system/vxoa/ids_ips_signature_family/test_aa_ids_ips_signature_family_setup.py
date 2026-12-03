import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance

pytestmark = [
    pytest.mark.systemtest_ids_ips_signature_family,
    pytest.mark.test_aa_ids_ips_signature_family_setup
]
class TestAAIdsIpsSignatureFamilySetup(SystemVxoaIDSIPSSignatureFamilyTemp, TestCase):
    """
    Setup base config for IDS/IPS signature family testcases.
    VXOA-XXXXX Testcase to setup base config for IDS/IPS testcases
    Steps:
    Set Labels
    Enable vrf
    Load <redacted-ip>_95721 build (suricata 44x build) on ECV-D appliance.
    Verify appliance is installed correctly.
    Set advanced security license
    Configure ids and verify.
    Configure BIO and apply to ECVA,B and ECVC.
    Verify expected tunnels count.
    author: ddaneswari
    """

    def init_test(self):
        #Due to uppliance downgrade version mismatch tunneld error are comming which ca be neglected so skipping error
        self.skip_error_check = True

    def test_aa_ids_ips_signature_family_setup(self):
        self.addLabels()
        self.enable_vrf()
        self.step.genStep("Install appliances to %s using upgrade script." % self.suricata_4x_build)
        image_url = f"http://<redacted-ip>/builds/latest/image-{self.suricata_4x_build}.img"
        #session = ApplianceSession(self.sps[3])
        session = self.spsessions[3]
        UpgradeAppliance.upgrade_func(session, self.suricata_4x_build, image_url)
        session = ApplianceSession(self.sps[3])
        [session.execute(x) for x in self.sps[3]['init_script'].split('\r\n')]
        time.sleep(200)
        self.spsessions[3] = self.spsession[self.suricata_4x_sps_name[0]] = ApplianceSession(self.sps[3])
        #self.spsessions[3] = self.spsession[self.suricata_4x_sps_name[0]]
        self.step.genStep("Verify appliance is installed correctly.")
        app_version = session.execute("show version")
        assert_true(self.suricata_4x_build in app_version, f"appliance is not installed with version {self.suricata_4x_build}")

        self.check_suricata_engine_version() #Just for logging suricata versions

        self.assign_adv_sec_license(license_type="adv_sec_standard")
        self.apply_ids_ips(mode='ids')
        self.verify_ids_ips_state(mode='ids')
        self.check_ids_ips_eligibility()

        self.createBIO()
        #self.applyBIO() #suricata_6x_sps_name
        suricata_6x_sps = [{"name": i} for i in self.suricata_6x_sps_name]
        self.applyBIO(BIO="Catchall", sps=suricata_6x_sps)
        self.step.genStep("Verify expected number of tunnels are created")
        self.verifyTunnelsUpCount(self.spsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10,
                                   passthroughinclude=False)
