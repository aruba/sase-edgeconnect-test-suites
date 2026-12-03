import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_NAT_TE827_temp import SystemVxoaNATTE827Temp

pytestmark = [
    pytest.mark.test_cfd_vxoa_nat,
    pytest.mark.test_TE_1217_VXOA_72148_verify_public_ip_for_wan_interface_behind_NAT_with_rest_api
]
class test_TE_1217_VXOA_72148_verify_public_ip_for_wan_interface_behind_NAT_with_rest_api(SystemVxoaNATTE827Temp, TestCase):
    """
    Steps:-
    1. configure the WAN interface with VLAN, and also configure the NAT IP (behind NAT) on the deployment page.
    2. Call the REST API  "rest/json/networkInterfaces" using the HTTP GET method
    3. Verify for “public IP“ in interface-related information

    author: vikas
    Category/group:NAT
    Feature:NAT
    CFD: VXOA-72148 & TE-1217
    Supported version: 9.4.2+

    """

    def init(self):
        self.sps = GmsTestGlobals().getTestbed().SPs()
        self.tb_details = GmsTestGlobals().getTestbed()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step = StepGenerator(self.__class__.__doc__)

    def test_TE_1217_VXOA_72148_verify_public_ip_for_wan_interface_behind_NAT_with_rest_api(self):
        self.step.genInfo("Saving Deployment data before adding a new interface")
        self.deployment_data_b=applianceGetBySp(RestURL.DEPLOYMENT,self.sps[0])
        self.step.genStep("configure the WAN interface with VLAN, and also configure the NAT IP (behind NAT) on the deployment page")
        self.step.genInfo("Create a new interface wan3")
        self.spsession['ARAO-ECVA'].execute("system router rtr7 create interface wan3 wan")
        self.spsession['ARAO-ECVA'].execute(("system router rtr7 ip " + lab_credentials.get('ip_1754') + " /24 nexthop " + lab_credentials.get('ip_1753') + " vlan 10"))
        time.sleep(20)
        self.update_deployment_profile(sp=self.sps[0],all_update=False,interfaces=['wan3'],labels=['INET2'],fwmodes=['AllowAll'],vlan_update=True,nat_update=True,nat_configs=[(lab_credentials.get('ip_0705'))])

        time.sleep(10)
        self.step.genStep("Verify the “public IP“ in interface-related information")
        self.public_interface_data=applianceGetBySp(RestURL.NETWORK_INTERFACES,self.sps[0])
        interface_found_flag=False
        for i in self.public_interface_data['ifInfo']:
            if i['ifname'] == 'wan3.10':
                interface_found_flag = True
                assert_true(i['publicIp'] !='',"Publicip field is empty")
                assert_true(i['publicIp'] == (lab_credentials.get('ip_0705')),"Data is displayed in PublicIp field but it is incorrect")
        assert_true(interface_found_flag,"Interface not found in the data from restapi")

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            appliancePostBySp(RestURL.DEPLOYMENT,self.deployment_data_b,self.sps[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)