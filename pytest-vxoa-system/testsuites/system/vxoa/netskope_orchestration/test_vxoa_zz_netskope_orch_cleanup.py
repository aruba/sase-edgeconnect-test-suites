import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch,
    pytest.mark.systemtest_netskope_orch_mini,
    pytest.mark.test_vxoa_zz_netskope_orch_cleanup,
    pytest.mark.netskope_orch_sanity
]
class test_vxoa_zz_netskope_orch_cleanup(SystemNetskopeOrchTemp, TestCase):
    """
    Cleanup for Netskope orchestration testcases.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:
    1.Remove Netskope association from all Appliances
    2.Remove applied BIO & Delete the BIO
    3.Delete the Loopbcak Orchestration Interface
    4.Delete the Netskope Subscription

    """

    def test_vxoa_zz_netskope_orch_cleanup(self):
        self.step.genInfo(" ######### Remove Netskope association from all Appliances ##########")
        self.associate_appliance_to_netskope(remove_all=True)

        self.step.genInfo(" ######### Remove applied BIO & Delete the BIO ##########")
        self.removeBIO()

        self.step.genInfo(" ######### Delete the Loopbcak Orchestration Interface ##########")
        self.create_loopback_orch(remove_all=True)
        self.step.genInfo("Sleeping for tunnels/Location to get Removed")
        time.sleep(360)

        self.step.genInfo(" ######### Delete the Netskope Subscription ##########")
        self.delete_netskope_subscription()



