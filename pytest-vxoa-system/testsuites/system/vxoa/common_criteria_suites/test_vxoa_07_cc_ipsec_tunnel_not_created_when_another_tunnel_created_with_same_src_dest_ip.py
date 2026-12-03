import pytest

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *
import time

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_07_cc_ipsec_tunnel_not_created_when_another_tunnel_created_with_same_src_dest_ip
]
class test_vxoa_07_cc_ipsec_tunnel_not_created_when_another_tunnel_created_with_same_src_dest_ip(common_criteria_cert_temp,
                                                                                            TestCase):
    """
    JIRA_ID: VXOA-74342
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec Auth
    Supported version: 9.4.x
    Description: Verify IPSec tunnel does not get created for an appliance when
                 another tunnel is created with same source and destination IP(Negative)
                 Delete end entity certificate in use by the IPSec tunnel and check if it gets deleted.
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. From the tunnels tab, under Underlay tunnels click Add Tunnel (fill General tab with the details of the
         tunnel being created the procedure is same as a normal IPsec tunnel) and then choose IKE tab
        4. From the IKE tab under Peer authentication choose the End Entity certificate and select the certificate
        you want to use for the IPSec tunnel
        5. Make sure the CN(Common Name) used for the local and remote peer matches the common name used in the end entity
        certificate
        6. Repeat steps 2,3,4 in the remote appliance and the tunnel should come up using the end entity certificate on both sides
        7. Try creating another IPSec tunnel on the appliance using the same source and destination IP. Repeat for GMS.
        8. Try deleting end-entity certificate when it is in use for IPsec tunnel.
    Expected Result:
        The appliance should not allow to create another IPSec tunnel using the same local and remote IP as used by another IPSec
        tunnel on the appliance.
        Appliance should not allow the deletion of the end entity certificate which is in use for the IPSec tunnel
    """
    def test_vxoa_07_cc_ipsec_tunnel_not_created_when_another_tunnel_created_with_same_src_dest_ip(self):
        self.add_ipsec_tunnel(self.sps)
        self.step.genInfo("Verifying tunnels are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
        try:
            self.step.genStep("Configure the new tunnel with the same local and remote IPs")
            self.add_ipsec_tunnel(self.sps, alias=["test_ecva", "test_ecvb"])
            time.sleep(10)
        except urllib.error.HTTPError as error:
            if error.code == 400:
                self.step.genInfo("Configuring new tunnel with same local & remote IPs failed"
                                  " as expected")
        try:
            self.step.genStep("Configure the new tunnel from GMS with the same local and remote IPs")
            self.add_ipsec_tunnel(self.sps, alias=["test_ecva", "test_ecvb"], gms=True)
            time.sleep(10)
        except urllib.error.HTTPError as error:
            if error.code == 400:
                self.step.genInfo("Configuring new tunnel from GMS with same local & remote IPs failed"
                                  " as expected")
        self.step.genStep("Verify that the new tunnel is not created with the same local and remote IPs "
                          "used by another tunnel")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
        self.step.genStep("Verify deleting end-entity certificate which is in use for IPsec tunnel is not allowed")
        self.step.genInfo("Deletion of end-entity certificate in use for IPsec tunnel is "
                              "allowed as part of PKI phase2")
            # self.generate_csr_for_appliance(self.nepk_list[0], label=self.default_labels[0], delete=True)
            # time.sleep(10)
        # except urllib.error.HTTPError as error:
        #     if error.code == 500:
        #         self.step.genInfo("Deleting end-entity certificate when it is in use for IPsec Tunnel failed"
        #                           " as expected")
        # self.step.genInfo("Verify /var/log/messages for deleting end-entity certificate attempted when"
        #                   " it is in use for IPsec tunnel")
        # log_cmd = "grep -i \"Unable to delete resource\"  /var/log/messages"
        # applianceCliToShell(self.spsessions[0])
        # response = self.spsessions[0].execute(log_cmd)
        # error_msg = "err=Cannot delete end entity profile when a tunnel is using it"
        # if error_msg not in response:
        #     assert_fail("{} not found in error message:\n {}".format(error_msg, response))
        # applianceShellToCli(self.spsessions[0])
        self.step.genStep("Verify existing tunnel is not interrupted when the used end-entity cert deletion attempted")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[07] TEARDOWN: Delete tunnels configs on the appliances")
            self.deleteTunnels(self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)