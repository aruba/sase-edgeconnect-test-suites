import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.IP_Anonymization,
    pytest.mark.IP_Anonymization_flow_export,
    pytest.mark.IP_Anonymization_fw_ids,
    pytest.mark.test_00_ip_anonymization_setup
]
class Test00IPAnonymizationSetup(SystemVxoaIPAnonymizationTemp, SystemVxoaIDSIPSTemp,TestCase):
    """
    Setup for IP Anonymization use cases.
    author: jkumar
    """
    def setUp(self):
        self.init()
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_zones = self.drive_data['all_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']
        self.beyond9520 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0441')))


    def test_00_ip_anonymization_setup(self):
        self.enable_vrf()
        self.assign_adv_sec_license(license_type="adv_sec_standard")
        self.apply_ids_ips(mode='ids')
        self.verify_ids_ips_state(mode='ids')
        self.check_ids_ips_eligibility()
        self.update_deployment_profile(
            sp=self.sps[0], all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])
        self.update_deployment_profile(
            sp=self.sps[1], all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])
        self.rest = GmsRest()
        self.createBIO(BIOdetail=self.biodetail)
        self.applyBIO()
        if self.beyond9520:
            url = "ids/autoSignatureUpdateState"
            data = {"auto": "on"}
            putGmsRestSession(url, data)
        resp = getGmsRestSession(GmsRestURL.IDS_IPS_UPDATE_SIGNATURES)
        time.sleep(60)


    def tearDown(self):
        pass




