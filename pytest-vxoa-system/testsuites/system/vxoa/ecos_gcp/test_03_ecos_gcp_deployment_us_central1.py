import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.ecos_gcp,
    pytest.mark.gcp_ecos_deployment,
    pytest.mark.test_03_ecos_gcp_deployment_us_central1
]

class test_03_ecos_gcp_deployment_us_central1(GcpDeploymentEcosTemp,unittest.TestCase):

    """
        VXOA-80386:Testcase to Deploy, Upgrade and Delete an EdgeConnect VM Instance in the US Central 1 Zone

        Supported Version: <redacted-ip>+
        Category/group: gcp_cloud
        Feature: EdgeConnect Deployment
        author: nikhitha

        steps:

        1. Create Firewall in GCP.
        2. Create EdgeConnect VM Instance.
        3. Get External IP of the deployed EdgeConnect.
        4. Connect to the EdgeConnect via SSH and reset password.
        5. Get the latest version of the EdgeConnect and download the corresponding image and copy it to the EdgeConnect.
        6. Upgrade the EdgeConnect with the new image and reboot.
        7. Verify Upgrade.
        8. Delete Firewall.
        9. Delete EdgeConnect Instance.

    """

    def init(self):
        zone = self.drive_data['zone_us_central1'][0]
        region = self.drive_data['region'][2]
        return zone, region

    def test_03_ecos_gcp_deployment_aus_central1(self):
        self.gcpDeploymentEcosTemp()

