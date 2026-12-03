import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_aruba_central,
    pytest.mark.test_aruba_central_aa_setup
]
class TestArubaCentralSetup(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    Setup for Aruba Central Test Cases.
    author: <redacted>

    Testcases:
    1	Test the Customer ID field for Aruba Central Subscription
    2	Test Email and password for Aruba Central Subscription
    3	Test Client ID and Client Secret for Aruba Central subscription
    4	Verify the Documentation Domain field on Aruba Central Subscription page
    5	Verify that the Test tab shows the test connectivity for the subscription
    6	Test the save button option for Aruba Central Subscription
    7	Verify all the states for Aruba Central status NonConnected Connected etc
    8	Put wrong entries for email, password, client id and secret and verify the connection status
    9	Delete the account and verify that all the information is cleared from Aruba Central Subscription page
    10	Add/Edit/Delete the Aruba Central Subscription details
    11	Verify the server logs while add/edit/delete for subscription details
    12	Verify the audit logs for add/edit/delete Aruba Central Subscription
    13	Verify that the check for site list updates sends the query to Aruba Central for new site addition
    14	For a given appliance, verify the auto suggestion field for Aruba Central
    15	Create a site on Aruba Central. Use the same address on edge connect and verify that the Edge Connect is automatically assigned to Aruba Central site
    16	Create a site on Aruba Central. Use different address on edge connect and verify that the Edge Connect is not auto assigned to Aruba Central site
    17	Delete a site on Aruba Central and verify that the remapping takes place on orchetsrator to the closest site/none
    18	Some site might not be auto assigned. Try to manually assign those sites to Aruba Central Site mapping
    19	Verify that when the location on Aruba Central and Edge connect does not match and you map site manually, the site mapping recommends Alternative Aruba Central Site
    20	Verify site mapping for Edge-HA appliance
    21	Assign same location to appliances and verify that all the sites are mapped to same Aruba Central site
    22	Assign different location to Edge connect and verify that the sites are correctly mapped
    23	Edit the site location on Edge Connect and verify that Aruba Central mapping is changed automatically and is auto assigned for sites which are not assigned
    24	Add location and site details on Edge connect using pre config and verify that the Aruba Central auto assignment works
    """

    def init(self):
        self.gms_beyond_9040 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')
        assert_true(self.gms_beyond_9040, "Feature not supported in this version, exiting")

    def test_aruba_central_setup(self):
        self.setupHAWithDHCP()
        self.verifyTunnelForHA()


    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
