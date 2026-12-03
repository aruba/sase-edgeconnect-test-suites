import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import json


pytestmark = [
    pytest.mark.systemtest_netskope_orch_HA,
    pytest.mark.systemtest_netskope_orch_mini_HA,
    pytest.mark.test_vxoa_zz_netskope_HA_cleanup,
    pytest.mark.netskope_orch_sanity
]
class test_vxoa_zz_netskope_HA_cleanup(SystemNetskopeOrchTemp,TestCase):
    """
    Cleanup for zscaler orchestration HA testcases.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:
    1.Remove Netskope association from all Appliances
    2.Remove applied BIO & Delete the BIO
    3.Delete the Loopbcak Orchestration Interface
    4.Restore the Deployment from old deployment file Created in Setup
    5.Delete HA Group
    6.Delete the Netskope Subscription
    """

    def test_vxoa_zz_netskope_HA_cleanup(self):
        self.step.genInfo(" ######### Remove Netskope association from all Appliances ##########")
        self.associate_appliance_to_netskope(remove_all=True)

        self.step.genInfo(" ######### Remove applied BIO & Delete the BIO ##########")
        self.removeBIO()

        self.step.genInfo(" ######### Delete the Loopbcak Orchestration Interface ##########")
        self.create_loopback_orch(remove_all=True)

        self.step.genInfo(" ######### Restore the Deployment from old deployment file Created in "
                          "setup ##########")
        with open("app1_netskope_dep.yaml", 'r') as fw1:
            fw1.seek(0)
            content = fw1.readlines()
            self.old_app1_deployment = json.loads(content[0])
            fw1.close()

        with open("app2_netskope_dep.yaml", 'r') as fw2:
            fw2.seek(0)
            content = fw2.readlines()
            self.old_app2_deployment = json.loads(content[0])
            fw2.close()

        self.step.genInfo(" ######### Delete HA Group ##########")
        self.deleteHAgroup()
        self.step.genInfo("Sleeping for tunnels/Location to get Removed")
        time.sleep(300)

        self.step.genInfo(" ######### Delete Netskope Subscription Credentials ##########")
        self.delete_netskope_subscription()





