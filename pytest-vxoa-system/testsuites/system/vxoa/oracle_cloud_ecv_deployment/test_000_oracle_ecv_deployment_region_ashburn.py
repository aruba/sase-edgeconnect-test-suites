import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_oracle,
    pytest.mark.test_000_oracle_ecv_deployment_region_ashburn
]
class Test000OracleEcvDeploymentRegionAshburn(SystemVxoaOracleCloud, TestCase):
    """
     VXOA-79001: VXOA-73778 test case to deploy ecv in oracle cloud US EAST(ashburn) region
     author: gboga
     Test steps:
            1. Creating vcn
            2. Creating subnet
            3. Creating internet gateway
            4. update route table
            5. Updating security list
            6. Create instance with the image Oracle-Cloud-<redacted-ip>_96892-image available in oracle cloud ashburn region
            7. Get the public ip of the instance
            8. Resetting the password of the instance and configure hostname
            9. Configuring portal and gms details on the appliance
            5. get the serial number and Approve discovered appliance on GMS
            6. Upgrade the appliance image to latest build
            7. Verify upgrade is successful
    Feature Name: Oracle Cloud
    Support From: 9.3.7+
    """
    def init(self):
        self.region = self.drive_data['region'][0]
        self.availability_domain = self.drive_data['availability_domain'][0]  # Availability Domain

    def test_000_oracle_ecv_deployment_region_ashburn(self):
        self.step.genInfo("start Deploying ECV on Oracle Cloud")
        self.deploy_ecv_oracle()
        self.step.genInfo("Successfully Deployed ECV on Oracle Cloud")






